#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pymysql
import pymysql.cursors
import sys
import re
import unicodedata
import hashlib
import os
import json
import time
from datetime import datetime

class BaseMigrateCommand:
    def __init__(self, api_source, db_config, log_path=None):
        self.api_source = api_source
        self.db_config = db_config
        self.raw_api_data_table = 'raw_api_data'
        self.products_table = 'products'
        self.genres_table = 'genres'
        self.product_genres_table = 'product_genre'
        self.actresses_table = 'actresses'
        self.product_actress_table = 'product_actress'
        self.makers_table = 'makers'
        self.labels_table = 'labels'
        self.series_table = 'series'
        self.directors_table = 'directors'
        self.authors_table = 'authors'
        self.product_author_table = 'product_author'
        self.pdo = None

        self.log_path = log_path
        self.log_file = log_path

        self.connect_db()

    def connect_db(self, retry_count=0):
        """データベース接続を確立する"""
        if self.pdo is None:
            self.log_message("データベースへの接続を試みます。")
            try:
                self.pdo = pymysql.connect(
                    host=self.db_config['host'],
                    user=self.db_config['user'],
                    password=self.db_config['password'],
                    database=self.db_config['database'],
                    charset=self.db_config['charset'],
                    cursorclass=pymysql.cursors.DictCursor,
                    connect_timeout=10
                )
                self.log_message("データベースに接続しました。")
            except pymysql.MySQLError as e:
                self.log_message(f"データベース接続エラー: {e}", "CRITICAL")
                if retry_count < 3:
                    self.log_message(f"接続を再試行します... (試行 {retry_count + 1})", "WARNING")
                    time.sleep(5)
                    self.connect_db(retry_count + 1)
                else:
                    self.log_message("再試行回数を超えました。プログラムを終了します。", "CRITICAL")
                    sys.exit(1)

    def log_message(self, message, level="INFO"):
        """ログファイルとコンソールの両方にメッセージを書き込む（基本形）"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] [{level}] {message}"

        print(log_entry)

        if self.log_file:
            try:
                with open(self.log_file, 'a', encoding='utf-8') as f:
                    f.write(log_entry + '\n')
            except IOError as e:
                print(f"[{timestamp}] [ERROR] ログファイルの書き込みに失敗しました: {e}", file=sys.stderr)

    def handle(self):
        raise NotImplementedError("handle() method must be implemented by subclasses.")

    def execute(self):
        """コマンドの実行エントリーポイント"""
        self.log_message(f"--- {self.api_source}商品データ移行を開始します。---")
        try:
            self.handle()
        except Exception as e:
            self.handle_exception(e, "コマンドの実行中に予期せぬエラーが発生しました。💔")
        finally:
            self.disconnect_db()

    def disconnect_db(self):
        """データベース接続をクローズする"""
        if self.pdo:
            self.pdo.close()
            self.pdo = None
            self.log_message("データベース接続を閉じました。👋")

    def get_or_create_entity(self, table_name, api_source, api_id, entity_name, cursor=None):
        """
        指定されたテーブルにエンティティが存在するか確認し、なければ作成してIDを返す。
        """
        if not entity_name:
            return None

        if not cursor:
            with self.pdo.cursor() as c:
                return self._get_or_create_entity_with_cursor(table_name, api_source, api_id, entity_name, c)
        else:
            return self._get_or_create_entity_with_cursor(table_name, api_source, api_id, entity_name, cursor)

    def _get_or_create_entity_with_cursor(self, table_name, api_source, api_id, entity_name, cursor):
        """カーソルを使ってエンティティを検索・作成する内部ヘルパーメソッド"""
        api_id_str = str(api_id)

        # INSERT ... ON DUPLICATE KEY UPDATE を使用してアトミックに処理
        insert_sql = f"INSERT INTO `{table_name}` (`api_source`, `api_id`, `name`) VALUES (%s, %s, %s) ON DUPLICATE KEY UPDATE `id` = LAST_INSERT_ID(`id`), `name` = VALUES(`name`)"

        try:
            cursor.execute(insert_sql, (api_source, api_id_str, entity_name))

            # 新規挿入の場合はlastrowid、更新の場合はlast_insert_id()の結果を取得
            entity_id = cursor.lastrowid

            if entity_id == 0:
                # 既存レコードが更新された場合、IDを再取得
                search_sql = f"SELECT id FROM `{table_name}` WHERE `api_source` = %s AND `api_id` = %s"
                cursor.execute(search_sql, (api_source, api_id_str))
                result = cursor.fetchone()
                if result:
                    entity_id = result['id']
                else:
                    self.log_message(f"挿入/更新後もレコードが見つかりません。テーブル: {table_name}, ID: {api_id_str}", "ERROR")
                    return None

            return entity_id

        except pymysql.MySQLError as e:
            self.log_message(f"エンティティの新規作成中にデータベースエラーが発生しました。テーブル: {table_name}, 名前: {entity_name}, エラー: {e}", "ERROR")
            return None

    def get_or_create_canonical_actress(self, api_source, api_actress_id, actress_name, ruby_name=None, cursor=None):
        """女優テーブルで正規化された女優データを取得または作成する"""
        if not actress_name:
            return None

        if not cursor:
            with self.pdo.cursor() as c:
                return self._get_or_create_canonical_actress_with_cursor(api_source, api_actress_id, actress_name, ruby_name, c)
        else:
            return self._get_or_create_canonical_actress_with_cursor(api_source, api_actress_id, actress_name, ruby_name, cursor)

    def _get_or_create_canonical_actress_with_cursor(self, api_source, api_actress_id, actress_name, ruby_name, cursor):
        api_actress_id_str = str(api_actress_id)

        # 1. API IDで検索
        search_by_api_id_sql = "SELECT id FROM `actresses` WHERE `api_source` = %s AND `api_id` = %s"
        cursor.execute(search_by_api_id_sql, (api_source, api_actress_id_str))
        result = cursor.fetchone()
        if result:
            return result['id']

        # 2. API IDで見つからなかった場合、名前で検索
        search_by_name_sql = "SELECT id FROM `actresses` WHERE `name` = %s"
        cursor.execute(search_by_name_sql, (actress_name,))
        result = cursor.fetchone()
        if result:
            return result['id']

        # 3. どちらでも見つからない場合、新規挿入
        insert_sql = "INSERT INTO `actresses` (`api_source`, `api_id`, `name`, `ruby`) VALUES (%s, %s, %s, %s)"
        try:
            cursor.execute(insert_sql, (api_source, api_actress_id_str, actress_name, ruby_name))
            return cursor.lastrowid
        except pymysql.MySQLError as e:
            if e.args[0] == 1062:
                self.log_message(f"女優の重複エントリエラー。名前: {actress_name}。既に存在するレコードを再取得します。", "WARNING")
                cursor.execute(search_by_name_sql, (actress_name,))
                result = cursor.fetchone()
                if result:
                    return result['id']
                else:
                    self.log_message(f"重複エラー発生後も女優が見つかりません。名前: {actress_name}", "ERROR")
                    return None
            else:
                self.log_message(f"女優データの新規作成中にデータベースエラーが発生しました。名前: {actress_name}, エラー: {e}", "ERROR")
                return None

    def update_counts_for_all_entities(self):
        """
        すべてのエンティティ（メーカー、レーベル、シリーズなど）の製品数を更新する。
        """
        self.log_message("すべてのエンティティの製品数カウントを更新します。")
        try:
            with self.pdo.cursor() as cursor:
                self._update_entity_counts(self.makers_table, 'maker_id', None, cursor)
                self._update_entity_counts(self.labels_table, 'label_id', None, cursor)
                self._update_entity_counts(self.series_table, 'series_id', None, cursor)
                self._update_entity_counts(self.directors_table, 'director_id', None, cursor)
                self._update_entity_counts(self.genres_table, self.product_genres_table, 'genre_id', cursor)
                self._update_entity_counts(self.actresses_table, self.product_actress_table, 'actress_id', cursor)
                self._update_entity_counts(self.authors_table, self.product_author_table, 'author_id', cursor)
                self.pdo.commit()
                self.log_message("エンティティの製品数カウントが更新されました。✅", "INFO")
        except (pymysql.MySQLError, Exception) as e:
            self.pdo.rollback()
            self.log_message(f"エンティティの製品数カウント更新中にエラーが発生しました。ロールバックします。エラー詳細: {e}", "CRITICAL")

    def _update_entity_counts(self, entity_table, relation_table_or_column, entity_column=None, cursor=None):
        """個々のエンティティの製品数を更新する内部ヘルパーメソッド。"""
        if cursor is None:
            raise ValueError("カーソルが提供されていません。")

        # リレーションシップテーブルが存在する場合のクエリ
        if entity_column:
            sql = f"""
                UPDATE `{entity_table}` AS t1
                JOIN (
                    SELECT `{entity_column}`, COUNT(DISTINCT `product_id`) AS product_count
                    FROM `{relation_table_or_column}`
                    GROUP BY `{entity_column}`
                ) AS t2
                ON t1.id = t2.{entity_column}
                SET t1.product_count = t2.product_count
            """
        # productsテーブルに直接IDが格納されている場合のクエリ
        else:
            sql = f"""
                UPDATE `{entity_table}` AS t1
                JOIN (
                    SELECT `{relation_table_or_column}`, COUNT(*) AS product_count
                    FROM `{self.products_table}`
                    WHERE `{relation_table_or_column}` IS NOT NULL
                    GROUP BY `{relation_table_or_column}`
                ) AS t2
                ON t1.id = t2.{relation_table_or_column}
                SET t1.product_count = t2.product_count
            """
        try:
            cursor.execute(sql)
            self.log_message(f"テーブル `{entity_table}` の製品数カウントを更新しました。", "INFO")
        except pymysql.MySQLError as e:
            self.log_message(f"テーブル `{entity_table}` の製品数カウント更新中にエラー: {e}", "ERROR")

    def fetch_next_raw_api_data(self, api_source, last_id, limit=100):
        """
        raw_api_dataテーブルから次の未処理レコードを取得する。
        """
        sql = f"SELECT `id`, `raw_json_data` FROM `{self.raw_api_data_table}` WHERE `migrated` = 0 AND `api_source` = %s AND `id` > %s ORDER BY `id` ASC LIMIT %s"
        with self.pdo.cursor() as cursor:
            cursor.execute(sql, (api_source, last_id, limit))
            return cursor.fetchall()

    def fetch_product_ids_by_api_product_ids(self, api_product_ids, cursor):
        """api_product_idからデータベースのIDを取得する"""
        if not api_product_ids:
            return {}

        placeholders = ', '.join(['%s'] * len(api_product_ids))
        sql = f"SELECT api_product_id, id FROM `{self.products_table}` WHERE api_source = %s AND api_product_id IN ({placeholders})"

        cursor.execute(sql, (self.api_source, *api_product_ids))
        return {item['api_product_id']: item['id'] for item in cursor.fetchall()}

    def sync_product_relations(self, table, relations_data, product_id_map, product_id_column, entity_id_column, cursor):
        """商品と関連エンティティの中間テーブルを同期する"""
        try:
            product_ids_to_sync = [product_id_map.get(api_id) for api_id in relations_data.keys() if product_id_map.get(api_id)]
            if product_ids_to_sync:
                delete_sql = f"DELETE FROM `{table}` WHERE `{product_id_column}` IN ({', '.join(['%s'] * len(product_ids_to_sync))})"
                cursor.execute(delete_sql, product_ids_to_sync)
                self.log_message(f"{len(product_ids_to_sync)} 件のリレーションを {table} から削除しました。", "INFO")

            insert_values = []
            for api_product_id, entity_ids in relations_data.items():
                product_id = product_id_map.get(api_product_id)
                if product_id and entity_ids:
                    for entity_id in entity_ids:
                        insert_values.append((product_id, entity_id))

            if insert_values:
                insert_sql = f"INSERT INTO `{table}` (`{product_id_column}`, `{entity_id_column}`) VALUES (%s, %s)"
                cursor.executemany(insert_sql, insert_values)
                self.log_message(f"{len(insert_values)} 件のリレーションを {table} に同期しました。", "INFO")
        except pymysql.MySQLError as e:
            self.log_message(f"リレーションシップの同期中にデータベースエラー ({table}): " + str(e), "CRITICAL")
            raise

    def bulk_insert_or_update_products(self, products, cursor):
        """製品データを一括で挿入または更新する"""
        if not products:
            return

        columns = list(products[0].keys())
        column_list = ', '.join([f"`{col}`" for col in columns])
        placeholders = ', '.join(['%s'] * len(columns))
        update_list = ', '. join([f"`{col}` = VALUES(`{col}`)" for col in columns])

        sql = f"INSERT INTO `{self.products_table}` ({column_list}) VALUES ({placeholders}) ON DUPLICATE KEY UPDATE {update_list}"

        data_values = [tuple(p.values()) for p in products]

        try:
            cursor.executemany(sql, data_values)
        except pymysql.MySQLError as e:
            self.log_message("製品データの一括挿入/更新でデータベースエラー: " + str(e), "CRITICAL")
            raise

    def bulk_update_raw_api_data_migrated_status(self, record_ids, cursor):
        """raw_api_dataテーブルのmigratedフラグを一括更新する"""
        if not record_ids:
            return

        placeholders = ', '.join(['%s'] * len(record_ids))
        sql = f"UPDATE `{self.raw_api_data_table}` SET `migrated` = 1 WHERE `id` IN ({placeholders})"

        cursor.execute(sql, tuple(record_ids))

    def handle_exception(self, e, message):
        self.log_message(f"{message} - エラー詳細: {e}", "CRITICAL")
        self.disconnect_db()
        sys.exit(1)

    def _parse_date(self, date_str):
        """様々な日付フォーマットをパースする"""
        if not date_str:
            return None
        try:
            # DUGAの形式: YYYY/MM/DD を最初に試す
            return datetime.strptime(date_str, '%Y/%m/%d').strftime('%Y-%m-%d %H:%M:%S')
        except ValueError:
            try:
                # FANZAの形式: YYYY-MM-DD HH:MM:SS を試す
                return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d %H:%M:%S')
            except ValueError:
                self.log_message(f"日付データ '{date_str}' がどのフォーマットにも一致しませんでした。", "WARNING")
                return None
