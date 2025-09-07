#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# /var/www/tiper.live/python_scripts/sokmil_migrator.py

import os
import sys
import json
import re
from datetime import datetime
import pymysql

# --- パス設定の修正 ---
APP_ROOT = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.join(APP_ROOT, '..')
sys.path.append(PROJECT_ROOT)

try:
    from dotenv import load_dotenv
    dotenv_path = os.path.join(PROJECT_ROOT, '.env')
    if not os.path.exists(dotenv_path):
        raise FileNotFoundError(f"dotenvファイルが見つかりません: {dotenv_path}")
    load_dotenv(dotenv_path)

    import python_scripts.config as app_config
    from python_scripts.sokmil_migrator_base import BaseMigrateCommand
except ImportError as e:
    print(f"共通モジュールのインポートに失敗しました: {e}", file=sys.stderr)
    sys.exit(1)
except FileNotFoundError as e:
    print(f"{e}", file=sys.stderr)
    sys.exit(1)


class MigrateSOKMILProducts(BaseMigrateCommand):
    """
    SOKMIL APIから取得した生データを整形し、
    products, makers, labels, series, directors, genres, actressesテーブルに移行する
    コマンドクラス。
    """
    def __init__(self):
        db_config_from_file = app_config.DB_CONFIG
        db_config_for_base = {
            'DB_HOST': db_config_from_file.get('host'),
            'DB_USERNAME': db_config_from_file.get('user'),
            'DB_PASSWORD': db_config_from_file.get('password'),
            'DB_DATABASE': db_config_from_file.get('database'),
        }
        super().__init__(api_source="SOKMIL", db_config=db_config_for_base)
        required_keys = ['DB_HOST', 'DB_USERNAME', 'DB_PASSWORD', 'DB_DATABASE']
        if not all(key in db_config_for_base and db_config_for_base[key] for key in required_keys):
            error_message = f"データベース設定に、必要なキーがありません。不足しているキー: {[key for key in required_config if not db_config_for_base.get(key)]}"
            self.log_message(error_message, "CRITICAL")
            sys.exit(1)
        self.log_message("MigrateSOKMILProducts::__init__() が呼び出されました。移行処理を開始します。🎉", "INFO")

    def handle(self):
        try:
            self.log_message("MigrateSOKMILProducts::handle()メソッドの実行を開始します。")
            last_id = 0
            batch_size = 500
            total_records_processed = 0

            while True:
                raw_api_data = self.fetch_next_raw_api_data(self.api_source, last_id, batch_size)
                if not raw_api_data:
                    self.log_message("処理すべきレコードがありませんでした。")
                    break

                self.log_message(f"--- バッチ処理を開始します (last_id: {last_id}, 件数: {len(raw_api_data)}) ---")

                entity_data = self._collect_all_entity_data(raw_api_data)
                entity_maps = self._bulk_process_entities(entity_data)
                products_to_insert = self._prepare_products_for_db(raw_api_data, entity_maps)

                if not products_to_insert:
                    self.log_message("products_to_insert が空です。")

                self.bulk_insert_or_update_products(products_to_insert)
                api_product_ids = [p['api_product_id'] for p in products_to_insert]
                product_id_map = self.fetch_product_ids_by_api_product_ids(api_product_ids)
                genre_relations, actor_relations = self._prepare_relations(raw_api_data, product_id_map, entity_maps)
                self.sync_product_relations(self.product_genres_table, genre_relations, 'product_id', 'genre_id')
                self.sync_product_relations(self.product_actress_table, actor_relations, 'product_id', 'actress_id')
                raw_data_ids = [row['id'] for row in raw_api_data]
                self.bulk_update_raw_api_data_migrated_status(raw_data_ids)

                total_records_processed += len(raw_api_data)
                last_id = raw_api_data[-1]['id']
                self.log_message(f"--- バッチ処理が完了しました。現在の処理件数: {total_records_processed} ---")

            self.log_message("全バッチ処理が完了しました。各エンティティのプロダクトカウントを更新します。")
            self.update_counts_for_all_entities()
            self.log_message(f"SOKMIL商品データ移行完了. 合計{total_records_processed}件のレコードを処理しました。")

        except Exception as e:
            self.handle_exception(e, "SOKMIL商品データ移行中に予期せぬエラー")
        finally:
            self.log_message("MigrateSOKMILProducts::handle()メソッドの実行が完了しました。")

    def _parse_product_data(self, data):
        """ 単一の商品データから必要な情報を抽出・整形する """
        api_product_id = data.get('id')
        if not api_product_id:
            self.log_message(f"商品IDがありません。スキップします。", "WARNING")
            return None
        self.log_message(f"商品ID: {api_product_id}", "DEBUG")

        # "volume" から数値部分を抽出
        volume_str = data.get('volume', '0分')
        volume_match = re.search(r'(\d+)', volume_str)
        volume = int(volume_match.group(1)) if volume_match else 0

        # "imageURL"からメイン画像とサムネイル画像を抽出
        image_url_data = data.get('imageURL')
        main_image_url = image_url_data.get('large') if isinstance(image_url_data, dict) else None
        thumbnail_url = image_url_data.get('list') if isinstance(image_url_data, dict) else None

        # 価格情報を抽出
        price = 0
        price_info = data.get('prices')
        if isinstance(price_info, dict):
            price_str = price_info.get('price')
            if price_str and price_str.replace('~', '').isdigit():
                price = int(price_str.replace('~', ''))
            elif 'deliveries' in price_info and isinstance(price_info['deliveries'].get('delivery'), list):
                try:
                    min_price = min(int(d['price']) for d in price_info['deliveries']['delivery'] if isinstance(d, dict) and 'price' in d)
                    price = min_price
                except (ValueError, TypeError) as e:
                    self.log_message(f"商品ID {api_product_id} の価格データ処理中にエラーが発生: {e}", "WARNING")

        # リリース日を抽出・整形
        release_date = data.get('date')
        if release_date:
            try:
                release_date_obj = datetime.strptime(release_date, '%Y-%m-%d %H:%M:%S')
                release_date = release_date_obj.strftime('%Y-%m-%d %H:%M:%S')
            except ValueError:
                self.log_message(f"商品ID {api_product_id} の日付データが無効です: {release_date}", "WARNING")
                release_date = None

        iteminfo = data.get('iteminfo', {})
        raw_maker = iteminfo.get('maker')
        raw_label = iteminfo.get('label')
        raw_series = iteminfo.get('series')
        raw_director = iteminfo.get('director')
        raw_genres = iteminfo.get('genre', [])
        raw_actresses = iteminfo.get('actor', [])

        return {
            'api_source': self.api_source,
            'api_product_id': api_product_id,
            'title': data.get('title'),
            'url': data.get('URL'),
            'affiliate_url': data.get('affiliateURL'),
            'release_date': release_date,
            'price': price,
            'volume': volume,
            'sample_movie_url': data.get('sampleMovieURL', {}).get('url'),
            'description': None,
            'created_at': datetime.now(),
            'updated_at': datetime.now(),
            'main_image_url': main_image_url,
            'thumbnail_url': thumbnail_url,
            'raw_maker_name': raw_maker[0].get('name') if isinstance(raw_maker, list) and raw_maker else (raw_maker.get('name') if isinstance(raw_maker, dict) else None),
            'raw_label_name': raw_label[0].get('name') if isinstance(raw_label, list) and raw_label else (raw_label.get('name') if isinstance(raw_label, dict) else None),
            'raw_series_name': raw_series[0].get('name') if isinstance(raw_series, list) and raw_series else (raw_series.get('name') if isinstance(raw_series, dict) else None),
            'raw_director_name': raw_director[0].get('name') if isinstance(raw_director, list) and raw_director else (raw_director.get('name') if isinstance(raw_director, dict) else None),
            'raw_genres': raw_genres,
            'raw_actresses': raw_actresses,
        }

    def _collect_all_entity_data(self, raw_api_data):
        entity_data = {
            'makers': {}, 'labels': {}, 'series': {},
            'directors': {}, 'genres': {}, 'actresses': {}
        }
        for row in raw_api_data:
            try:
                data = json.loads(row['raw_json_data'])
                items = data.get('result', {}).get('items', [])
                for item in items:
                    iteminfo = item.get('iteminfo', {})
                    for key, entity_dict in [('maker', 'makers'), ('label', 'labels'), ('series', 'series'), ('director', 'directors')]:
                        entity_list = iteminfo.get(key)
                        if isinstance(entity_list, list) and entity_list and isinstance(entity_list[0], dict) and entity_list[0].get('name'):
                            entity_name = entity_list[0]['name']
                            entity_id = entity_list[0].get('id', '')
                            entity_data[entity_dict][entity_name] = entity_id
                        elif isinstance(entity_list, dict) and entity_list.get('name'):
                            entity_name = entity_list['name']
                            entity_id = entity_list.get('id', '')
                            entity_data[entity_dict][entity_name] = entity_id
                    if isinstance(iteminfo.get('genre'), list):
                        for genre_data in iteminfo['genre']:
                            if isinstance(genre_data, dict) and genre_data.get('name'):
                                entity_data['genres'][genre_data['name']] = genre_data.get('id', '')
                    actor_data = iteminfo.get('actor')
                    actors_list = actor_data if isinstance(actor_data, list) else ([actor_data] if isinstance(actor_data, dict) else [])
                    for actor in actors_list:
                        if isinstance(actor, dict) and actor.get('name'):
                            normalized_name = re.sub(r'\(.*?\)', '', actor['name']).strip()
                            entity_data['actresses'][normalized_name] = {
                                'api_id': actor.get('id', ''),
                                'ruby': actor.get('ruby', '')
                            }
            except json.JSONDecodeError as e:
                self.log_message(f"レコードID {row['id']} のJSONデコードエラー: {e}", "ERROR")
            except Exception as e:
                self.log_message(f"レコードID {row['id']} のデータ収集中に予期せぬエラー: {e}", "ERROR")
        return entity_data

    def _bulk_process_entities(self, entity_data):
        entity_maps = {
            'makers': {}, 'labels': {}, 'series': {},
            'directors': {}, 'genres': {}, 'actresses': {}
        }
        for table in ['makers', 'labels', 'series', 'directors', 'genres']:
            for name, api_id in entity_data[table].items():
                entity_id = self.get_or_create_entity(table, self.api_source, api_id, name)
                if entity_id:
                    entity_maps[table][name] = entity_id
        for name, details in entity_data['actresses'].items():
            canonical_id = self.get_or_create_canonical_actress(self.api_source, details['api_id'], name, details['ruby'])
            if canonical_id:
                entity_maps['actresses'][name] = canonical_id
        return entity_maps

    def _prepare_products_for_db(self, raw_api_data, entity_maps):
        products = []
        for row in raw_api_data:
            try:
                data = json.loads(row['raw_json_data'])
                items = data.get('result', {}).get('items', [])
                for product_item in items:
                    product_data = self._parse_product_data(product_item)
                    if product_data is None:
                        continue
                    product_data['maker_id'] = entity_maps['makers'].get(product_data.get('raw_maker_name'))
                    product_data['label_id'] = entity_maps['labels'].get(product_data.get('raw_label_name'))
                    product_data['series_id'] = entity_maps['series'].get(product_data.get('raw_series_name'))
                    product_data['director_id'] = entity_maps['directors'].get(product_data.get('raw_director_name'))
                    del product_data['raw_maker_name']
                    del product_data['raw_label_name']
                    del product_data['raw_series_name']
                    del product_data['raw_director_name']
                    del product_data['raw_genres']
                    del product_data['raw_actresses']
                    products.append(product_data)
            except Exception as e:
                self.log_message(f"レコードID {row['id']} のプロダクトデータ準備中にエラー: {e}", "ERROR")
        return products

    def _prepare_relations(self, raw_api_data, product_id_map, entity_maps):
        genre_relations = {}
        actor_relations = {}
        for row in raw_api_data:
            try:
                data = json.loads(row['raw_json_data'])
                items = data.get('result', {}).get('items', [])
                for product_item in items:
                    api_product_id = product_item.get('id')
                    product_id = product_id_map.get(api_product_id)
                    if not product_id:
                        continue
                    iteminfo = product_item.get('iteminfo', {})
                    genre_ids = []
                    if isinstance(iteminfo.get('genre'), list):
                        for genre_data in iteminfo['genre']:
                            if isinstance(genre_data, dict) and genre_data.get('name'):
                                name = genre_data['name']
                                if name in entity_maps['genres']:
                                    genre_ids.append(entity_maps['genres'][name])
                    if genre_ids:
                        genre_relations[product_id] = genre_ids
                    actor_ids = []
                    actor_data = iteminfo.get('actor')
                    actors_list = actor_data if isinstance(actor_data, list) else ([actor_data] if isinstance(actor_data, dict) else [])
                    for actor in actors_list:
                        if isinstance(actor, dict) and actor.get('name'):
                            normalized_name = re.sub(r'\(.*?\)', '', actor['name']).strip()
                            if normalized_name in entity_maps['actresses']:
                                actor_ids.append(entity_maps['actresses'][normalized_name])
                    if actor_ids:
                        actor_relations[product_id] = actor_ids
            except Exception as e:
                self.log_message(f"レコードID {row['id']} のリレーション準備中にエラー: {e}", "ERROR")
        return genre_relations, actor_relations

if __name__ == "__main__":
    migrator = MigrateSOKMILProducts()
    migrator.execute()
