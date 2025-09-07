#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# /var/www/tiper.live/python_scripts/duga_migrator.py

import os
import sys
import json
import re
from datetime import datetime
import pymysql

# --- パス設定の修正 ---
APP_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.append(APP_ROOT)
PROJECT_ROOT = os.path.join(APP_ROOT, '..')
sys.path.append(PROJECT_ROOT)

# 環境変数を読み込む
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(PROJECT_ROOT, '.env'))

    import config as app_config
    from duga_migrator_base import BaseMigrateCommand
except ImportError as e:
    print(f"共通モジュールのインポートに失敗しました: {e}")
    sys.exit(1)

class MigrateDUGAProducts(BaseMigrateCommand):
    """
    DUGA APIから取得した生データを整形し、
    products, makers, labels, series, directors, genres, actressesテーブルに移行する
    コマンドクラス。
    """
    def __init__(self):
        db_config = app_config.DB_CONFIG
        log_path = os.path.join(PROJECT_ROOT, 'storage', 'logs', 'duga_migrator.log')

        super().__init__(api_source="DUGA", db_config=db_config, log_path=log_path)
        self.log_message("MigrateDUGAProducts::__init__() が呼び出されました。移行処理を開始します。🎉", "INFO")

    def handle(self):
        """
        データ移行のメイン処理。
        raw_api_dataテーブルからデータをバッチで取得し、加工・移行する。
        """
        try:
            self.log_message("MigrateDUGAProducts::handle()メソッドの実行を開始します。")

            last_id = 0
            batch_size = 500
            total_records_processed = 0

            while True:
                raw_api_data = self.fetch_next_raw_api_data(self.api_source, last_id, batch_size)

                if not raw_api_data:
                    self.log_message("処理すべきレコードがありませんでした。")
                    break

                try:
                    self.pdo.begin()
                    with self.pdo.cursor() as cursor:
                        self.log_message(f"--- バッチ処理を開始します (last_id: {last_id}, 件数: {len(raw_api_data)}) ---")

                        products_to_insert = []
                        entity_data = {
                            'makers': {}, 'labels': {}, 'series': {},
                            'directors': {}, 'genres': {}, 'actresses': {},
                            'authors': {}
                        }
                        raw_data_ids = []

                        for row in raw_api_data:
                            raw_data_ids.append(row['id'])
                            try:
                                data = json.loads(row['raw_json_data'])

                                product = self._parse_product_data(data)
                                if not product:
                                    continue
                                products_to_insert.append(product)

                                self._collect_entity_data(data, entity_data)

                            except json.JSONDecodeError as e:
                                self.log_message(f"レコードID {row['id']} のJSONデコードエラー: {e}", "ERROR")
                                continue
                            except Exception as e:
                                self.log_message(f"レコードID {row['id']} のデータ収集中にエラー: {e}", "ERROR")
                                continue

                        entity_maps = self._bulk_process_entities(entity_data, cursor)

                        final_products = self._link_entities_to_products(products_to_insert, entity_maps)

                        self.bulk_insert_or_update_products(final_products, cursor)

                        api_product_ids = [p['api_product_id'] for p in final_products]
                        product_id_map = self.fetch_product_ids_by_api_product_ids(api_product_ids, cursor)

                        genre_relations, actor_relations, author_relations = self._prepare_relations(raw_api_data, product_id_map, entity_maps)
                        self.sync_product_relations(self.product_genres_table, genre_relations, product_id_map, 'product_id', 'genre_id', cursor)
                        self.sync_product_relations(self.product_actress_table, actor_relations, product_id_map, 'product_id', 'actress_id', cursor)
                        self.sync_product_relations(self.product_author_table, author_relations, product_id_map, 'product_id', 'author_id', cursor)

                        self.bulk_update_raw_api_data_migrated_status(raw_data_ids, cursor)

                    self.pdo.commit()
                    total_records_processed += len(raw_api_data)
                    last_id = raw_api_data[-1]['id']
                    self.log_message(f"--- バッチ処理が完了しました。現在の処理件数: {total_records_processed} ---")

                except pymysql.MySQLError as e:
                    self.log_message(f"データベーストランザクション中にエラーが発生しました: {e}", "CRITICAL")
                    self.pdo.rollback()
                    raise

            self.log_message("全バッチ処理が完了しました。各エンティティのプロダクトカウントを更新します。")
            self.update_counts_for_all_entities()
            self.log_message(f"DUGA商品データ移行完了. 合計{total_records_processed}件のレコードを処理しました。")

        except Exception as e:
            self.handle_exception(e, "DUGA商品データ移行中に予期せぬエラー")
        finally:
            self.log_message("MigrateDUGAProducts::handle()メソッドの実行が完了しました。")

    def _parse_product_data(self, data):
        api_product_id = data.get('productid')
        if not api_product_id:
            self.log_message(f"商品IDがありません。スキップします。", "WARNING")
            return None

        # --- 画像URLのパースロジック ---
        main_image_url = None
        if 'jacketimage' in data and isinstance(data['jacketimage'], list):
            for item in data['jacketimage']:
                if 'large' in item:
                    main_image_url = item['large']
                    break

        thumbnail_url = None
        if 'posterimage' in data and isinstance(data['posterimage'], list):
            for item in data['posterimage']:
                if 'large' in item:
                    thumbnail_url = item['large']
                    break

        # --- サンプル動画URLのパースロジック ---
        sample_movie_url = None
        if 'samplemovie' in data and isinstance(data['samplemovie'], list) and data['samplemovie']:
            sample_movie_data = data['samplemovie'][0]
            if isinstance(sample_movie_data, dict) and 'midium' in sample_movie_data:
                sample_movie_url = sample_movie_data['midium'].get('movie')

        # --- 価格のパースロジック ---
        price = data.get('price')
        try:
            if price is not None:
                price_str = re.sub(r'[^\d]', '', str(price).split('～')[0])
                if price_str:
                    price = int(price_str)
                else:
                    price = 0
            else:
                price = 0
        except (ValueError, TypeError):
            self.log_message(f"商品ID {api_product_id} の価格データが無効です: {price}", "WARNING")
            price = 0

        # --- リリース日のパースロジック ---
        release_date = data.get('releasedate')
        if release_date:
            try:
                release_date = datetime.strptime(release_date, '%Y/%m/%d').strftime('%Y-%m-%d')
            except ValueError:
                self.log_message(f"商品ID {api_product_id} の日付データが無効です: {release_date}", "WARNING")
                release_date = None

        # --- アフィリエイトURLの取得 ---
        affiliate_url = data.get('affiliateurl')

        # productsテーブルのすべてのカラムに対応するキーを明示的に定義
        return {
            'api_source': self.api_source,
            'api_product_id': api_product_id,
            'service_code': None,
            'floor_code': None,
            'title': data.get('title'),
            'original_title': data.get('originaltitle'),
            'item_url': data.get('url'),
            'image_url': main_image_url,
            'description': data.get('caption', ''),
            'url': data.get('url'),
            'affiliate_url': affiliate_url,
            'sample_movie_url': sample_movie_url,
            'status': 'published',
            'main_image_url': main_image_url,
            'image_path': None,
            'category': None,
            'thumbnail_url': thumbnail_url,
            'release_date': release_date,
            'dvd_id': data.get('itemno'),
            'product_code': data.get('productid'),
            'price': price,
            'raw_json_data': json.dumps(data, ensure_ascii=False),
            'volume': data.get('volume'),
            'maker_id': None,
            'label_id': None,
            'series_id': None,
            'director_id': None,
            'raw_maker_name': data.get('makername'),
            'raw_label_name': data.get('label', [{}])[0].get('name') if data.get('label') else None,
            'raw_series_name': data.get('series', [{}])[0].get('name') if data.get('series') else None,
            'raw_director_name': data.get('director', [{}])[0].get('name') if data.get('director') else None,
            'created_at': datetime.now(),
            'updated_at': datetime.now(),
        }

    def _link_entities_to_products(self, products_to_insert, entity_maps):
        linked_products = []
        for p in products_to_insert:
            p['maker_id'] = entity_maps['makers'].get(p.get('raw_maker_name'))
            p['label_id'] = entity_maps['labels'].get(p.get('raw_label_name'))
            p['series_id'] = entity_maps['series'].get(p.get('raw_series_name'))
            p['director_id'] = entity_maps['directors'].get(p.get('raw_director_name'))

            # 生のエンティティ名カラムを削除して最終的なデータ形式に整形
            del p['raw_maker_name']
            del p['raw_label_name']
            del p['raw_series_name']
            del p['raw_director_name']

            linked_products.append(p)
        return linked_products

    # `_collect_entity_data` メソッド全体
    def _collect_entity_data(self, data, entity_data):
    # メーカーの情報を収集
        maker_name = data.get('makername')
        if maker_name:
            entity_data['makers'][maker_name] = '' # api_idが存在しないため、空文字列を設定

    # ラベルの情報を収集
        label_data = data.get('label', [{}])
        if label_data and 'name' in label_data[0]:
            entity_data['labels'][label_data[0]['name']] = label_data[0].get('id', '')

    # シリーズの情報を収集
        series_data = data.get('series', [{}])
        if series_data and 'name' in series_data[0]:
            entity_data['series'][series_data[0]['name']] = series_data[0].get('id', '')

    # ディレクターの情報を収集
        director_data = data.get('director', [{}])
        if director_data and 'name' in director_data[0]:
            entity_data['directors'][director_data[0]['name']] = director_data[0].get('id', '')

    # ジャンルの情報を収集
        for genre_data in data.get('category', []):
            genre_details = genre_data.get('data', {})
            if genre_details.get('name'):
                entity_data['genres'][genre_details['name']] = genre_details.get('id', '')

    # 女優の情報を収集
        for actor_data in data.get('performer', []):
            actor_details = actor_data.get('data', {})
            if actor_details.get('name'):
                normalized_name = re.sub(r'\(.*?\)', '', actor_details['name']).strip()
                entity_data['actresses'][normalized_name] = {
                    'api_id': actor_details.get('id', ''),
                    'ruby': actor_details.get('kana', '')
                    }

    # 著者の情報を収集
        for author_data in data.get('author', []):
            author_details = author_data.get('data', {})
            if author_details.get('name'):
                entity_data['authors'][author_details['name']] = author_details.get('id', '')

    def _bulk_process_entities(self, entity_data, cursor):
        entity_maps = {
            'makers': {}, 'labels': {}, 'series': {},
            'directors': {}, 'genres': {}, 'actresses': {},
            'authors': {}
        }

        for table in ['makers', 'labels', 'series', 'directors', 'genres', 'authors']:
            for name, api_id in entity_data[table].items():
                entity_id = self.get_or_create_entity(table, self.api_source, api_id, name, cursor)
                if entity_id:
                    entity_maps[table][name] = entity_id

        for name, details in entity_data['actresses'].items():
            canonical_id = self.get_or_create_canonical_actress(self.api_source, details['api_id'], name, details['ruby'], cursor)
            if canonical_id:
                entity_maps['actresses'][name] = canonical_id

        return entity_maps

    def _prepare_relations(self, raw_api_data, product_id_map, entity_maps):
        genre_relations = {}
        actor_relations = {}
        author_relations = {}
        for row in raw_api_data:
            data = json.loads(row['raw_json_data'])
            api_product_id = data.get('productid')
            product_id = product_id_map.get(api_product_id)

            if not product_id:
                continue

            # ジャンルのリレーションシップを準備
            genre_ids = []
            for genre_data in data.get('category', []):
                genre_name = genre_data.get('data', {}).get('name')
                if genre_name and genre_name in entity_maps['genres']:
                    genre_ids.append(entity_maps['genres'][genre_name])
            if genre_ids:
                genre_relations[api_product_id] = genre_ids

            # 女優のリレーションシップを準備
            actor_ids = []
            for actor_data in data.get('performer', []):
                actor_name = actor_data.get('data', {}).get('name')
                if actor_name:
                    normalized_name = re.sub(r'\(.*?\)', '', actor_name).strip()
                    if normalized_name in entity_maps['actresses']:
                        actor_ids.append(entity_maps['actresses'][normalized_name])
            if actor_ids:
                actor_relations[api_product_id] = actor_ids

            # 著者のリレーションシップを準備
            author_ids = []
            for author_data in data.get('author', []):
                author_name = author_data.get('data', {}).get('name')
                if author_name and author_name in entity_maps['authors']:
                    author_ids.append(entity_maps['authors'][author_name])
            if author_ids:
                author_relations[api_product_id] = author_ids

        return genre_relations, actor_relations, author_relations

if __name__ == "__main__":
    migrator = MigrateDUGAProducts()
    migrator.execute()
