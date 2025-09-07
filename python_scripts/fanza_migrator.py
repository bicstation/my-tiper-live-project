#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# /var/www/tiper.live/python_scripts/fanza_migrator.py

import os
import sys
import json
import re
from datetime import datetime
import pymysql
import pymysql.cursors
import unicodedata
import hashlib
from dotenv import load_dotenv
import traceback
import argparse
import logging

# プロジェクトのルートディレクトリをパスに追加
APP_ROOT = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.join(APP_ROOT, '..')
sys.path.append(PROJECT_ROOT)
sys.path.append(APP_ROOT)

# .envファイルを先に読み込む
load_dotenv(os.path.join(PROJECT_ROOT, '.env'))

try:
    # configモジュールとBaseMigrateCommandをインポート
    import config as app_config
    from fanza_migrator_base import BaseMigrateCommand
except ImportError as e:
    print(f"致命的なエラー: 共通モジュールのインポートに失敗しました - {e}", file=sys.stderr)
    traceback.print_exc()
    sys.exit(1)


# 取得したいサービスとフロアのリスト
TARGET_SERVICES_AND_FLOORS = {
    'digital': ['videoa', 'videoc', 'nikkatsu', 'anime'],
    'monthly': ['premium', 'vr', 'standard'],
    'mono': ['dvd', 'goods', 'anime', 'pcgame', 'book'],
    'pcgame': ['digital_pcgame'],
    'doujin': ['digital_doujin'],
    'ebook': ['comic', 'novel', 'photo'],
}


class MigrateFANZAProducts(BaseMigrateCommand):
    """
    raw APIレコードからFANZA商品データと関連エンティティをメインのテーブルに移行するクラス
    """

    def __init__(self, start_id=None):
        log_path = os.path.join(PROJECT_ROOT, 'logs', 'fanza_migrator.log')
        super().__init__(api_source='fanza', db_config=app_config.DB_CONFIG, log_path=log_path)
        self.start_id = start_id

    def handle(self):
        """
        メインの移行処理を実行する。
        """
        self.log_message("FANZA商品データ移行スクリプトを開始します。🚀", "INFO")

        limit = 100
        last_id = self.start_id if self.start_id is not None else 0

        while True:
            raw_records = self.fetch_next_raw_api_data(last_id, limit)
            if not raw_records:
                self.log_message("未移行のレコードが見つかりませんでした。処理を終了します。✅", "INFO")
                # ループを抜ける前にカウントを更新
                self.update_counts_for_all_entities()
                return

            self.log_message(f"--- 新しいバッチの処理を開始します。レコード数: {len(raw_records)} ---", "INFO")

            # バッチ内の最後のレコードIDを更新
            last_id = raw_records[-1]['id']

            for record in raw_records:
                record_id = record['id']

                self.log_message(f"レコードID {record_id} の処理を開始します...", "INFO")

                try:
                    raw_data = json.loads(record['raw_json_data'])
                    items = raw_data.get('result', {}).get('items', [])

                    if not items:
                        self.log_message(f"レコードID {record_id} のJSONデータに 'items' が見つからなかったためスキップします。", "WARNING")
                        continue

                    for item in items:
                        service_code = record.get('api_service') or item.get('service_code')
                        floor_code = record.get('api_floor') or item.get('floor_code')

                        if not service_code or not floor_code:
                            self.log_message(f"レコードID {record_id} の製品データに service_code または floor_code が存在しません。スキップします。", "WARNING")
                            continue

                        parser_map = {
                            'digital': {'videoa': self._parse_digital_video, 'videoc': self._parse_digital_video, 'nikkatsu': self._parse_digital_video, 'anime': self._parse_digital_video, 'digital_pcgame': self._parse_digital_book, 'digital_doujin': self._parse_digital_book},
                            'monthly': {'premium': self._parse_digital_video, 'vr': self._parse_digital_video, 'standard': self._parse_digital_video},
                            'mono': {'dvd': self._parse_videocd_item, 'goods': self._parse_other_services, 'anime': self._parse_videocd_item, 'pcgame': self._parse_other_services, 'book': self._parse_other_services},
                            'ebook': {'comic': self._parse_ebook_item, 'novel': self._parse_ebook_item, 'photo': self._parse_ebook_item}
                        }

                        parser = parser_map.get(service_code, {}).get(floor_code)
                        if parser:
                            parsed_data = parser(item, service_code, floor_code, raw_data)
                            product_data = parsed_data['product']

                            self.log_message("--- productsテーブルに書き込む前のデータ ---", "INFO")
                            self.log_message(f"  アフィリエイトURL: {product_data.get('affiliate_url')}", "DEBUG")
                            self.log_message(f"  サンプル動画URL: {product_data.get('sample_movie_url')}", "DEBUG")
                            self.log_message("-----------------------------------------", "INFO")

                            with self.pdo.cursor() as cursor:
                                self.pdo.ping(reconnect=True)
                                self.bulk_insert_or_update_products([parsed_data['product']], cursor)
                                self.pdo.commit()

                                api_product_id = product_data.get('api_product_id')
                                product_id_map = self.fetch_product_ids_by_api_product_ids([api_product_id], cursor)

                                if product_id_map:
                                    self.sync_product_relations(self.product_genres_table, {api_product_id: parsed_data['genres']}, product_id_map, 'product_id', 'genre_id', cursor)
                                    self.sync_product_relations(self.product_actors_table, {api_product_id: parsed_data['actresses']}, product_id_map, 'product_id', 'actress_id', cursor)
                                    self.sync_product_relations(self.product_authors_table, {api_product_id: parsed_data['authors']}, product_id_map, 'product_id', 'author_id', cursor)
                                    self.pdo.commit()
                                    self.log_message(f"製品ID {api_product_id} のリレーションシップの同期が完了しました。✅", "INFO")
                                else:
                                    self.log_message(f"警告: 製品ID {api_product_id} の内部IDが見つからなかったため、リレーションシップは同期されませんでした。", "WARNING")
                        else:
                            self.log_message(f"警告: レコードID {record_id} に対応するパーサーが見つかりませんでした。", "WARNING")

                    self.update_raw_api_data_migrated_status([record_id])

                except (json.JSONDecodeError, pymysql.MySQLError) as e:
                    self.log_message(f"レコードID {record_id} の処理中にエラーが発生しました: {e}", "CRITICAL")
                    self.log_message(f"Stack trace: {traceback.format_exc()}", "DEBUG")
                    self.pdo.rollback()
                except Exception as e:
                    self.log_message(f"レコードID {record_id} の処理中に予期せぬエラーが発生しました: {e}", "CRITICAL")
                    self.log_message(f"Stack trace: {traceback.format_exc()}", "DEBUG")
                    self.pdo.rollback()

            self.log_message("バッチ処理が正常に完了しました。✅", "INFO")

    def _extract_common_entities(self, product_data, iteminfo):
        """
        共通エンティティ（メーカー、ジャンルなど）を抽出し、データベースに登録する。
        """
        genres = []
        actresses = []
        authors = []

        # 辞書のキーを事前に設定し、存在しない場合はNoneを保持
        product_data['maker_id'] = None
        product_data['label_id'] = None
        product_data['series_id'] = None
        product_data['director_id'] = None

        entities_to_process = [
            ('maker', 'maker_id', self.makers_table),
            ('label', 'label_id', self.labels_table),
            ('series', 'series_id', self.series_table),
            ('director', 'director_id', self.directors_table),
        ]

        # raw_maker_nameをproductsテーブルに追加
        maker_info = iteminfo.get('maker')
        if maker_info and isinstance(maker_info, list) and maker_info:
            product_data['raw_maker_name'] = maker_info[0].get('name')
        elif maker_info and isinstance(maker_info, dict):
            product_data['raw_maker_name'] = maker_info.get('name')


        with self.pdo.cursor() as cursor:
            self.pdo.ping(reconnect=True)
            for json_key, db_col, db_table in entities_to_process:
                if json_key in iteminfo and isinstance(iteminfo[json_key], (dict, list)):
                    entities_list = iteminfo[json_key] if isinstance(iteminfo[json_key], list) else [iteminfo[json_key]]
                    for entity_info in entities_list:
                        entity_id = self.get_or_create_entity(db_table, self.api_source, entity_info.get('id'), entity_info.get('name'), cursor)
                        if entity_id:
                            product_data[db_col] = entity_id
                            self.log_message(f"DEBUG: 製品の {json_key} (ID: {entity_info.get('id')}, name: {entity_info.get('name')}) に紐づくDB ID: {entity_id}", "DEBUG")

            list_entities_to_process = [
                ('actress', 'actress', self.actresses_table, actresses),
                ('author', 'author', self.authors_table, authors),
                ('genre', 'genre', self.genres_table, genres),
            ]

            for json_key, _, db_table, entity_list in list_entities_to_process:
                if json_key in iteminfo and isinstance(iteminfo[json_key], list):
                    for entity_info in iteminfo[json_key]:
                        if isinstance(entity_info, dict):
                            entity_id = self.get_or_create_entity(db_table, self.api_source, entity_info.get('id'), entity_info.get('name'), cursor)
                            if entity_id:
                                entity_list.append(entity_id)
                                self.log_message(f"DEBUG: 製品の {json_key} (ID: {entity_info.get('id')}, name: {entity_info.get('name')}) に紐づくDB ID: {entity_id}", "DEBUG")

            self.pdo.commit()

        return {
            'product': product_data,
            'genres': genres,
            'actresses': actresses,
            'authors': authors,
        }

    def get_or_create_entity(self, table_name, api_source, api_id, entity_name, cursor):
        """
        APIエンティティ（メーカー、ジャンルなど）を取得または作成する。
        """
        if not entity_name:
            self.log_message(f"DEBUG: テーブル`{table_name}`へのエンティティ名が見つかりませんでした。スキップします。", "DEBUG")
            return None

        self.pdo.ping(reconnect=True)

        sql = f"SELECT id FROM {table_name} WHERE api_source = %s AND api_id = %s"
        cursor.execute(sql, (api_source, api_id))
        result = cursor.fetchone()
        if result:
            self.log_message(f"DEBUG: `{table_name}`でapi_id `{api_id}` が見つかりました。ID: {result['id']}", "DEBUG")
            return result['id']

        sql = f"SELECT id FROM {table_name} WHERE name = %s"
        cursor.execute(sql, (entity_name,))
        result = cursor.fetchone()
        if result:
            self.log_message(f"DEBUG: `{table_name}`に同名 `{entity_name}` のエンティティが既に存在します。ID: {result['id']}", "DEBUG")
            self.log_message(f"注意: テーブル`{table_name}`に同名のエンティティが既に存在します。api_id: {api_id}, name: {entity_name}", "WARNING")
            return result['id']

        try:
            sql = f"INSERT INTO {table_name} (api_source, api_id, name) VALUES (%s, %s, %s)"
            cursor.execute(sql, (api_source, api_id, entity_name))
            new_id = cursor.lastrowid
            self.log_message(f"DEBUG: `{table_name}`に新しいエンティティを挿入しました。ID: {new_id}, name: {entity_name}", "DEBUG")
            return new_id
        except pymysql.MySQLError as e:
            self.log_message(f"{table_name}へのエンティティ挿入中にエラーが発生しました: {e}", "CRITICAL")
            self.log_message(f"Values: ({api_source}, {api_id}, {entity_name})", "DEBUG")
            return None

    def update_raw_api_data_migrated_status(self, record_ids):
        """
        raw_api_dataテーブルのmigratedフラグを一括更新する。
        """
        if not record_ids:
            return

        with self.pdo.cursor() as cursor:
            self.pdo.ping(reconnect=True)
            placeholders = ', '.join(['%s'] * len(record_ids))
            sql = f"UPDATE {self.raw_api_table} SET migrated = 1 WHERE id IN ({placeholders})"
            try:
                cursor.execute(sql, record_ids)
                self.pdo.commit()
                self.log_message(f"レコードID {record_ids} の`migrated`フラグを更新しました。✅", "INFO")
            except pymysql.MySQLError as e:
                self.log_message(f"raw_api_dataテーブルの更新中にエラーが発生しました: {e}", "CRITICAL")
                self.log_message(f"Values: {record_ids}", "DEBUG")
                raise

    def _parse_digital_video(self, item, service_code, floor_code, raw_json_data):
        iteminfo = item.get('iteminfo', {})
        product_data = self._create_base_product_data(item, service_code, floor_code, raw_json_data, iteminfo)
        # FANZAデジタル動画の固有データを抽出
        product_data['volume'] = item.get('runtime_minutes')
        return self._extract_common_entities(product_data, iteminfo)

    def _parse_digital_book(self, item, service_code, floor_code, raw_json_data):
        iteminfo = item.get('iteminfo', {})
        product_data = self._create_base_product_data(item, service_code, floor_code, raw_json_data, iteminfo)
        # FANZAデジタル書籍の固有データを抽出
        # 今回のAPIレスポンスには書籍固有のデータは少ない
        return self._extract_common_entities(product_data, iteminfo)

    def _parse_videocd_item(self, item, service_code, floor_code, raw_json_data):
        iteminfo = item.get('iteminfo', {})
        product_data = self._create_base_product_data(item, service_code, floor_code, raw_json_data, iteminfo)
        # DVD/CDの固有データを抽出
        product_data['dvd_id'] = item.get('product_id')
        product_data['volume'] = iteminfo.get('runtime_minutes')
        return self._extract_common_entities(product_data, iteminfo)

    def _parse_ebook_item(self, item, service_code, floor_code, raw_json_data):
        iteminfo = item.get('iteminfo', {})
        product_data = self._create_base_product_data(item, service_code, floor_code, raw_json_data, iteminfo)
        # 電子書籍の固有データを抽出
        product_data['title'] = item.get('title') or iteminfo.get('title')
        return self._extract_common_entities(product_data, iteminfo)

    def _parse_other_services(self, item, service_code, floor_code, raw_json_data):
        iteminfo = item.get('iteminfo', {})
        product_data = self._create_base_product_data(item, service_code, floor_code, raw_json_data, iteminfo)
        # その他のサービス（グッズなど）の固有データを抽出
        product_data['title'] = item.get('title') or iteminfo.get('title')
        product_data['release_date'] = self.format_date(item.get('date') or iteminfo.get('date'))
        product_data['volume'] = iteminfo.get('runtime_minutes') or iteminfo.get('play_time')
        return self._extract_common_entities(product_data, iteminfo)

    def _create_base_product_data(self, item, service_code, floor_code, raw_json_data, iteminfo):
        processed_raw_data = json.dumps(raw_json_data, ensure_ascii=False) if isinstance(raw_json_data, (dict, list)) else raw_json_data

        sample_movie_url = None
        sample_movie_urls = item.get('sampleMovieURL')
        if sample_movie_urls and isinstance(sample_movie_urls, dict):
            # 優先度の高い解像度から順にURLを試行
            priority_keys = ["size_720_480", "size_644_414", "size_560_360", "size_476_306"]
            for key in priority_keys:
                if key in sample_movie_urls:
                    sample_movie_url = sample_movie_urls.get(key)
                    if sample_movie_url:
                        break

        affiliate_url = item.get('affiliateURL')

        # productsテーブルのすべてのカラムに対応するキーを明示的に定義
        return {
            'api_source': self.api_source,
            'api_product_id': item.get('content_id'),
            'service_code': service_code,
            'floor_code': floor_code,
            'title': item.get('title'),
            'original_title': None,
            'description': iteminfo.get('comment'),
            'price': self.parse_price(item.get('prices', {}).get('price')),
            'release_date': self.format_date(item.get('date')),
            'url': item.get('URL'),
            'affiliate_url': affiliate_url,
            'main_image_url': item.get('imageURL', {}).get('large'),
            'thumbnail_url': item.get('imageURL', {}).get('small'),
            'sample_movie_url': sample_movie_url,
            'volume': None,
            'dvd_id': item.get('dvd_id'),
            'product_code': item.get('product_id'),
            'raw_json_data': processed_raw_data,
            'status': 'published',
            'image_path': None,
            'category': None,
            'raw_maker_name': None,
            # _extract_common_entities()で値が設定されるキーも初期値としてNoneを設定
            'maker_id': None,
            'label_id': None,
            'series_id': None,
            'director_id': None,
        }


    def parse_price(self, price_str):
        if price_str is None:
            return None
        try:
            if isinstance(price_str, str):
                cleaned_price_str = price_str.replace(',', '').replace('~','')
                # 小数点を含むかチェック
                if '.' in cleaned_price_str:
                    return float(cleaned_price_str)
                else:
                    return int(cleaned_price_str)
            return None
        except (ValueError, TypeError):
            self.log_message(f"価格の解析に失敗しました: {price_str}", "WARNING")
            return None

    def format_date(self, date_str):
        if date_str is None:
            return None
        try:
            date_part = date_str.split(' ')[0]
            date_obj = datetime.strptime(date_part, '%Y-%m-%d')
            return date_obj.strftime('%Y-%m-%d')
        except (ValueError, TypeError):
            self.log_message(f"日付の解析に失敗しました: {date_str}", "WARNING")
            return None

    def update_counts_for_all_entities(self):
        """
        各エンティティテーブルの製品数カウントを更新する。
        """
        tables = {
            self.makers_table: 'maker_id',
            self.labels_table: 'label_id',
            self.series_table: 'series_id',
            self.genres_table: 'genre_id',
            self.directors_table: 'director_id',
            self.actresses_table: 'actress_id',
            self.authors_table: 'author_id',
        }

        try:
            self.pdo.ping(reconnect=True)
        except pymysql.MySQLError as e:
            self.log_message(f"データベース接続の再接続中にエラーが発生しました: {e}", "CRITICAL")
            return

        with self.pdo.cursor() as cursor:
            self.log_message("各エンティティの製品数カウントを更新します。", "INFO")

            for table_name, column_name in tables.items():
                if table_name in [self.genres_table, self.actresses_table, self.authors_table]:
                    link_table_map = {
                        self.genres_table: self.product_genres_table,
                        self.actresses_table: self.product_actors_table,
                        self.authors_table: self.product_authors_table,
                    }
                    link_table = link_table_map.get(table_name)
                    sql = f"""
                        UPDATE {table_name} AS t1
                        LEFT JOIN (
                            SELECT {column_name}, COUNT(*) AS product_count
                            FROM {link_table}
                            GROUP BY {column_name}
                        ) AS t2 ON t1.id = t2.{column_name}
                        SET t1.product_count = COALESCE(t2.product_count, 0)
                    """
                else:
                    sql = f"""
                        UPDATE {table_name} AS t1
                        LEFT JOIN (
                            SELECT {column_name}, COUNT(*) AS product_count
                            FROM {self.products_table}
                            WHERE {column_name} IS NOT NULL
                            GROUP BY {column_name}
                        ) AS t2 ON t1.id = t2.{column_name}
                        SET t1.product_count = COALESCE(t2.product_count, 0)
                    """
                try:
                    cursor.execute(sql)
                    self.log_message(f"テーブル `{table_name}` の製品数カウントを更新しました。✅", "INFO")
                except pymysql.MySQLError as e:
                    self.log_message(f"テーブル `{table_name}` の製品数カウント更新中にエラーが発生しました: {e}", "CRITICAL")

            self.pdo.commit()
            self.log_message("すべてのエンティティの製品数カウント更新が完了しました。🎉", "INFO")

    def __del__(self):
        if self.pdo:
            self.pdo.close()
            self.log_message("データベース接続を閉じました。👋", "INFO")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FANZA APIから製品データを移行します。")
    parser.add_argument('--start-id', type=int, help="処理を開始するraw_api_dataテーブルのIDを指定します。")
    args = parser.parse_args()

    try:
        fanza_migrator = MigrateFANZAProducts(start_id=args.start_id)
        fanza_migrator.handle()
    except Exception as e:
        print("致命的なエラー: メイン実行中に予期せぬエラーが発生しました。", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)
