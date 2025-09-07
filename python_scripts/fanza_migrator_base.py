#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import json
import pymysql
import pymysql.cursors
from dotenv import load_dotenv
import logging
import unicodedata
import hashlib
from datetime import datetime

# プロジェクトのルートディレクトリをパスに追加して、共通モジュールを読み込めるようにする
APP_ROOT = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.join(APP_ROOT, '..')
sys.path.append(PROJECT_ROOT)

class BaseMigrateCommand:
    """
    データ移行コマンドの基底クラス。
    データベース接続、トランザクション管理、共通ログ機能などを提供する。
    """
    def __init__(self, api_source, db_config, log_path):
        self.api_source = api_source
        self.db_config = db_config
        self.log_path = log_path
        self.pdo = None

        # テーブル名の定義
        self.raw_api_table = 'raw_api_data'
        self.products_table = 'products'
        self.makers_table = 'makers'
        self.labels_table = 'labels'
        self.series_table = 'series'
        self.genres_table = 'genres'
        self.directors_table = 'directors'
        self.actresses_table = 'actresses'
        self.authors_table = 'authors'
        self.product_genres_table = 'product_genre'
        self.product_actors_table = 'product_actress'
        self.product_authors_table = 'product_author'

        self._setup_logging()
        self._connect_db()

    def _setup_logging(self):
        """
        loggingモジュールを設定する
        """
        logging.basicConfig(
            filename=self.log_path,
            level=logging.INFO,
            format='[%(asctime)s] [%(levelname)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

    def _connect_db(self):
        """
        データベースへの接続を確立する
        """
        try:
            self.pdo = pymysql.connect(
                host=self.db_config['host'],
                user=self.db_config['user'],
                password=self.db_config['password'],
                database=self.db_config['database'],
                cursorclass=pymysql.cursors.DictCursor,
                # ping=True,
                autocommit=True, # ここでautocommitをTrueに設定
                charset='utf8mb4'
            )
            self.log_message("データベースへの接続に成功しました。🎉", "INFO")
        except pymysql.MySQLError as e:
            self.log_message(f"データベース接続エラー: {e}", "CRITICAL")
            sys.exit(1)

    def log_message(self, message, level="INFO"):
        """
        ログファイルとコンソールの両方にメッセージを書き込む。
        """
        log_level = level.upper()
        if log_level == "INFO":
            logging.info(message)
        elif log_level == "WARNING":
            logging.warning(message)
        elif log_level == "DEBUG":
            logging.debug(message)
        elif log_level == "CRITICAL":
            logging.critical(message)
        else:
            logging.info(message)

        print(f"[{log_level}] {message}")

    def handle(self):
        """
        メイン処理を実行する抽象メソッド。サブクラスで実装される必要がある。
        """
        raise NotImplementedError("サブクラスは handle() メソッドを実装する必要があります。")

    def fetch_next_raw_api_data(self, last_id, limit):
        """
        未移行のraw APIデータをデータベースから取得する。
        """
        try:
            self.pdo.ping(reconnect=True)
            with self.pdo.cursor(pymysql.cursors.DictCursor) as cursor:
                query = f"""
                    SELECT id, api_source, raw_json_data, api_service, api_floor
                    FROM {self.raw_api_table}
                    WHERE migrated = 0 AND id > %s AND api_source = %s
                    ORDER BY id ASC
                    LIMIT %s
                """
                cursor.execute(query, (last_id, self.api_source, limit))
                return cursor.fetchall()
        except Exception as e:
            self.log_message(f"raw APIデータの取得中にエラーが発生しました: {e}", "CRITICAL")
            return []

    def bulk_insert_or_update_products(self, products_data, cursor):
        """
        製品データを一括で挿入または更新する。
        """
        if not products_data:
            return

        # 動的にSQL文を組み立てる
        columns = list(products_data[0].keys())
        placeholders = ', '.join(['%s'] * len(columns))
        on_duplicate_updates = [f"{col}=VALUES({col})" for col in columns if col not in ['created_at']]

        # created_atは挿入時のみ設定し、更新時は除外
        columns_with_created_at = columns + ['created_at']
        placeholders_with_created_at = placeholders + ', NOW()'

        sql = f"""
            INSERT INTO {self.products_table} ({', '.join(columns_with_created_at)})
            VALUES ({placeholders_with_created_at})
            ON DUPLICATE KEY UPDATE {', '.join(on_duplicate_updates)}, updated_at = NOW()
        """

        values_list = [tuple(p.values()) for p in products_data]

        try:
            self.pdo.ping(reconnect=True)
            cursor.executemany(sql, values_list)
        except pymysql.MySQLError as e:
            self.log_message(f"productsテーブルへの一括挿入/更新中にエラーが発生しました: {e}", "CRITICAL")
            self.log_message(f"SQL: {sql}", "DEBUG")
            self.log_message(f"Values: {values_list}", "DEBUG")
            raise

    def fetch_product_ids_by_api_product_ids(self, api_product_ids, cursor):
        """
        api_product_idリストから内部のproduct_idを取得する
        """
        if not api_product_ids:
            return {}

        self.pdo.ping(reconnect=True)
        placeholders = ', '.join(['%s'] * len(api_product_ids))
        query = f"SELECT id, api_product_id FROM {self.products_table} WHERE api_product_id IN ({placeholders}) AND api_source = %s"
        cursor.execute(query, api_product_ids + [self.api_source])
        return {row['api_product_id']: row['id'] for row in cursor.fetchall()}

    def sync_product_relations(self, table_name, product_entity_map, product_id_map, product_id_col, entity_id_col, cursor):
        """
        製品とエンティティのリレーションシップを同期する（古いデータを削除して新規挿入）
        """
        if not product_entity_map or not product_id_map:
            return

        self.pdo.ping(reconnect=True)
        api_product_ids = list(product_entity_map.keys())
        product_ids = [product_id_map.get(api_id) for api_id in api_product_ids if api_id in product_id_map]

        if not product_ids:
            return

        delete_sql = f"DELETE FROM {table_name} WHERE {product_id_col} IN ({', '.join(['%s'] * len(product_ids))})"
        cursor.execute(delete_sql, product_ids)

        insert_values = []
        for api_id, entity_ids in product_entity_map.items():
            product_id = product_id_map.get(api_id)
            if product_id:
                for entity_id in entity_ids:
                    insert_values.append((product_id, entity_id))

        if insert_values:
            insert_sql = f"INSERT INTO {table_name} ({product_id_col}, {entity_id_col}) VALUES (%s, %s)"
            try:
                cursor.executemany(insert_sql, insert_values)
            except pymysql.MySQLError as e:
                self.log_message(f"{table_name} への一括挿入中にエラーが発生しました: {e}", "CRITICAL")
                raise

    def get_or_create_entity(self, table_name, api_source, api_id, entity_name, cursor):
        """
        APIエンティティ（メーカー、ジャンルなど）を取得または作成する。
        """
        if not entity_name:
            self.log_message(f"DEBUG: テーブル`{table_name}`へのエンティティ名が見つかりませんでした。スキップします。", "DEBUG")
            return None

        self.pdo.ping(reconnect=True)

        # 1. まず、api_idとapi_sourceで検索を試みる
        sql = f"SELECT id FROM {table_name} WHERE api_source = %s AND api_id = %s"
        cursor.execute(sql, (api_source, api_id))
        result = cursor.fetchone()
        if result:
            self.log_message(f"DEBUG: `{table_name}`でapi_id `{api_id}` が見つかりました。ID: {result['id']}", "DEBUG")
            return result['id']

        # 2. api_idで見つからなかった場合、nameだけで検索を試みる
        sql = f"SELECT id FROM {table_name} WHERE name = %s"
        cursor.execute(sql, (entity_name,))
        result = cursor.fetchone()
        if result:
            # 既存のレコードが見つかった場合、そのIDを返す
            # ログにapi_idの不一致を記録して、手動で修正が必要な可能性があることを示す
            self.log_message(f"DEBUG: `{table_name}`に同名 `{entity_name}` のエンティティが既に存在します。ID: {result['id']}", "DEBUG")
            self.log_message(f"注意: テーブル`{table_name}`に同名のエンティティが既に存在します。api_id: {api_id}, name: {entity_name}", "WARNING")
            return result['id']

        # 3. どちらの検索でも見つからなかった場合、新しいレコードを挿入する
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

    def update_raw_api_data_migrated_status(self, processed_ids, cursor):
        """
        raw_api_dataテーブルのmigratedフラグを一括更新する。
        """
        if not processed_ids:
            return

        self.pdo.ping(reconnect=True)
        placeholders = ', '.join(['%s'] * len(processed_ids))
        sql = f"UPDATE {self.raw_api_table} SET migrated = 1 WHERE id IN ({placeholders})"
        try:
            cursor.execute(sql, processed_ids)
        except pymysql.MySQLError as e:
            self.log_message(f"raw_api_dataテーブルの更新中にエラーが発生しました: {e}", "CRITICAL")
            raise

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
        """
        デストラクタでデータベース接続を閉じる。
        """
        if self.pdo:
            self.pdo.close()
            self.log_message("データベース接続を閉じました。👋", "INFO")
