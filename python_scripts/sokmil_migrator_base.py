#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pymysql
import pymysql.cursors
import sys
import os
import datetime
from contextlib import contextmanager
import json
import re

class BaseMigrateCommand:
    """
    データ移行処理の基盤となるコマンドクラス。
    データベース接続、ロギング、共通のCRUD操作メソッドを提供する。
    """
    def __init__(self, api_source, db_config, log_path=None):
        self.api_source = api_source
        self.db_config = db_config

        # ログパスを動的に設定
        APP_ROOT = os.path.dirname(os.path.abspath(__file__))
        PROJECT_ROOT = os.path.join(APP_ROOT, '..')
        self.log_path = log_path if log_path else os.path.join(PROJECT_ROOT, 'storage', 'logs', f'{api_source.lower()}_migrator.log')

        # データベースのテーブル名を定義
        self.raw_api_data_table = 'raw_api_data'
        self.products_table = 'products'
        self.genres_table = 'genres'
        self.product_genres_table = 'product_genre'
        self.actresses_table = 'actresses'
        self.actress_aliases_table = 'actress_aliases'
        self.product_actress_table = 'product_actress'
        self.makers_table = 'makers'
        self.labels_table = 'labels'
        self.series_table = 'series'
        self.directors_table = 'directors'

        self.pdo = None
        self.connect_db()

    @contextmanager
    def db_cursor(self, commit=True):
        """データベースカーソルを管理するコンテキストマネージャ"""
        try:
            with self.pdo.cursor() as cursor:
                yield cursor
            if commit:
                self.pdo.commit()
        except Exception as e:
            self.pdo.rollback()
            self.log_message(f"トランザクション中にエラーが発生しました。ロールバックします: {e}", "ERROR")
            raise e

    def connect_db(self):
        """データベース接続を確立する"""
        if self.pdo is None:
            self.log_message("データベースへの接続を試みます。")
            try:
                self.pdo = pymysql.connect(
                    host=self.db_config['DB_HOST'],
                    user=self.db_config['DB_USERNAME'],
                    password=self.db_config['DB_PASSWORD'],
                    database=self.db_config['DB_DATABASE'],
                    charset='utf8mb4',
                    cursorclass=pymysql.cursors.DictCursor
                )
                self.log_message("データベースに接続しました。✨")
            except pymysql.MySQLError as e:
                self.log_message(f"データベース接続エラー: {e}", "CRITICAL")
                self.handle_exception(e, "データベース接続エラー")

    def log_message(self, message, level="INFO"):
        """ログファイルとコンソールの両方にメッセージを書き込む"""
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] [{level}] {message}"
        print(log_entry)
        if self.log_path:
            try:
                log_dir = os.path.dirname(self.log_path)
                if not os.path.exists(log_dir):
                    os.makedirs(log_dir)
                with open(self.log_path, 'a', encoding='utf-8') as f:
                    f.write(log_entry + '\n')
            except IOError as e:
                print(f"[{timestamp}] [ERROR] ログファイルの書き込みに失敗しました: {e}", file=sys.stderr)

    def handle(self):
        raise NotImplementedError("handle() method must be implemented by subclasses.")

    def execute(self):
        """コマンドの実行エントリーポイント"""
        try:
            self.handle()
        except Exception as e:
            self.handle_exception(e, "コマンド実行中に予期せぬエラー")
        finally:
            self.disconnect_db()

    def disconnect_db(self):
        """データベース接続をクローズする"""
        if self.pdo:
            self.pdo.close()
            self.pdo = None
            self.log_message("データベース接続をクローズしました。")

    def get_or_create_entity(self, table_name, api_source, api_id, entity_name):
        """共通エンティティのIDを取得または作成する"""
        if not entity_name:
            return None

        try:
            with self.db_cursor(commit=True) as cursor:
                # 1. api_sourceとapi_idで既存レコードを検索
                sql_select_api_id = f"SELECT id FROM `{table_name}` WHERE api_source = %s AND api_id = %s"
                cursor.execute(sql_select_api_id, (api_source, api_id))
                result = cursor.fetchone()
                if result:
                    return result['id']

                # 2. どちらでも見つからない場合は新規作成
                sql_insert = f"INSERT INTO `{table_name}` (`api_source`, `api_id`, `name`, `created_at`, `updated_at`) VALUES (%s, %s, %s, NOW(), NOW())"
                cursor.execute(sql_insert, (api_source, api_id, entity_name))
                return cursor.lastrowid

        except pymysql.MySQLError as e:
            if e.args[0] == 1062:  # 重複キーエラー
                self.log_message(f"get_or_create_entityで重複エラー発生（{table_name}）: api_id={api_id}, name='{entity_name}'。再検索を試みます。", "WARNING")
                # 重複エラーが発生した場合、api_sourceとapi_idで再検索してIDを取得
                with self.db_cursor(commit=False) as cursor:
                    sql_select = f"SELECT id FROM `{table_name}` WHERE `api_source` = %s AND `api_id` = %s"
                    cursor.execute(sql_select, (api_source, api_id))
                    result = cursor.fetchone()
                    if result:
                        return result['id']
                    else:
                        self.log_message(f"重複エラー後もエンティティが見つかりません: {api_id}", "ERROR")
                        return None
            else:
                self.log_message(f"get_or_create_entity ({table_name})でデータベースエラーが発生: {e}", "CRITICAL")
                raise

    def get_or_create_canonical_actress(self, api_source, api_actress_id, actress_name, ruby_name=None):
        """
        女優専用の共通作成ロジック。
        別名（エイリアス）も管理する。
        """
        if not api_actress_id or not actress_name:
            self.log_message("api_actress_id または actress_name がありません。女優の処理をスキップします。", "WARNING")
            return None

        try:
            with self.db_cursor(commit=True) as cursor:
                # 1. api_sourceとapi_idで既存の女優を検索
                sql_select_actress = f"SELECT id, name FROM `{self.actresses_table}` WHERE `api_source` = %s AND `api_id` = %s"
                cursor.execute(sql_select_actress, (api_source, api_actress_id))
                actress = cursor.fetchone()

                if actress:
                    actress_id = actress['id']
                    # エイリアスを自動的に作成（元の名前が異なる場合）
                    if actress['name'] != actress_name:
                        self._create_actress_alias(actress_id, api_source, api_actress_id, actress_name, ruby_name, cursor)
                    return actress_id
                else:
                    # 2. api_idで見つからなければ、名前とルビで重複する女優を検索
                    sql_select_by_name = f"SELECT id FROM `{self.actresses_table}` WHERE `name` = %s OR `ruby` = %s"
                    cursor.execute(sql_select_by_name, (actress_name, ruby_name))
                    existing_actress_by_name = cursor.fetchone()

                    if existing_actress_by_name:
                        actress_id = existing_actress_by_name['id']
                        self.log_message(f"女優 '{actress_name}' の重複が見つかりました。既存ID {actress_id} を再利用します。", "WARNING")
                        # 見つかった女優IDに、新しいAPIの情報をエイリアスとして紐づける
                        self.log_message(f"女優ID {actress_id} に新しいエイリアス '{actress_name}' を追加します。", "INFO")
                        self._create_actress_alias(actress_id, api_source, api_actress_id, actress_name, ruby_name, cursor)
                        return actress_id
                    else:
                        # 3. どちらでも見つからない場合は新規作成
                        sql_insert_actress = f"INSERT INTO `{self.actresses_table}` (`api_source`, `api_id`, `name`, `ruby`, `created_at`, `updated_at`) VALUES (%s, %s, %s, %s, NOW(), NOW())"
                        cursor.execute(sql_insert_actress, (api_source, api_actress_id, actress_name, ruby_name))
                        actress_id = cursor.lastrowid
                        self.log_message(f"女優 '{actress_name}' を新規作成しました (ID: {actress_id})", "INFO")
                        return actress_id

        except pymysql.MySQLError as e:
            self.log_message(f"女優の取得/作成中にデータベースエラーが発生: {e}", "CRITICAL")
            raise

    def _create_actress_alias(self, actress_id, api_source, api_actress_id, alias_name, ruby_name, cursor):
        """女優の別名（エイリアス）を管理する内部ヘルパー"""
        try:
            # api_sourceとapi_idの組み合わせで既存のエイリアスを検索
            sql_select_alias = f"SELECT id FROM `{self.actress_aliases_table}` WHERE `api_source` = %s AND `api_id` = %s"
            cursor.execute(sql_select_alias, (api_source, api_actress_id))
            if cursor.fetchone():
                return

            # エイリアスが存在しない場合は新規挿入
            sql_insert_alias = f"INSERT INTO `{self.actress_aliases_table}` (`actress_id`, `api_source`, `api_id`, `alias_name`, `ruby`, `created_at`, `updated_at`) VALUES (%s, %s, %s, %s, %s, NOW(), NOW())"
            cursor.execute(sql_insert_alias, (actress_id, api_source, api_actress_id, alias_name, ruby_name))
            self.log_message(f"女優ID {actress_id} に新しいエイリアス '{alias_name}' を追加しました。", "INFO")
        except pymysql.MySQLError as e:
            if e.args[0] == 1062:  # 重複キーエラー
                self.log_message(f"女優エイリアスの重複エラー（api_source: {api_source}, api_id: {api_actress_id}）。スキップします。", "WARNING")
            else:
                self.log_message(f"女優エイリアスの作成中にデータベースエラーが発生: {e}", "ERROR")
                raise

    def fetch_next_raw_api_data(self, source, last_id, batch_size):
        """raw_api_dataテーブルから次のバッチデータを取得する"""
        self.log_message(f"raw_api_data からデータを取得しています (last_id: {last_id}, batch_size: {batch_size})", "INFO")
        try:
            with self.db_cursor(commit=False) as cursor:
                sql = f"""
                    SELECT id, raw_json_data
                    FROM `{self.raw_api_data_table}`
                    WHERE id > %s AND api_source = %s AND migrated = 0
                    ORDER BY id ASC
                    LIMIT %s
                """
                cursor.execute(sql, (last_id, source, batch_size))
                return cursor.fetchall()
        except Exception as e:
            self.log_message(f"生データの取得中にエラーが発生しました: {e}", "ERROR")
            return []

    def bulk_insert_or_update_products(self, products):
        """プロダクトデータをバルク挿入または更新する"""
        if not products:
            return

        self.log_message(f"{len(products)} 件のプロダクトデータを挿入または更新します。")
        try:
            with self.db_cursor(commit=True) as cursor:
                # `affiliate_url`をカラムリストに追加
                columns = [
                    'api_source', 'api_product_id', 'title', 'url', 'affiliate_url', 'release_date',
                    'price', 'volume', 'sample_movie_url', 'description', 'main_image_url', 'thumbnail_url',
                    'maker_id', 'label_id', 'series_id', 'director_id'
                ]

                # 現在の日時を動的に設定
                now = datetime.datetime.now()
                insert_cols_str = ', '.join([f"`{col}`" for col in columns] + ['`created_at`', '`updated_at`'])
                placeholders = ', '.join(['%s'] * len(columns) + ['%s', '%s'])

                # ON DUPLICATE KEY UPDATE 句を動的に生成
                update_cols = [f"`{col}` = VALUES(`{col}`)" for col in columns if col not in ['api_source', 'api_product_id']] + ['`updated_at` = VALUES(`updated_at`)']
                update_sql = " ON DUPLICATE KEY UPDATE " + ", ".join(update_cols)

                sql = f"INSERT INTO `{self.products_table}` ({insert_cols_str}) VALUES ({placeholders}){update_sql}"

                values = []
                for p in products:
                    row_values = [p.get(col) for col in columns] + [now, now]
                    values.append(tuple(row_values))

                cursor.executemany(sql, values)
                self.log_message(f"プロダクトの挿入/更新が完了しました。")

        except Exception as e:
            self.log_message(f"バルク挿入/更新中にエラーが発生しました: {e}", "CRITICAL")
            raise

    def fetch_product_ids_by_api_product_ids(self, api_product_ids):
        """APIプロダクトIDからデータベースのIDを取得する"""
        if not api_product_ids:
            return {}
        try:
            with self.db_cursor(commit=False) as cursor:
                placeholders = ', '.join(['%s'] * len(api_product_ids))
                sql = f"SELECT id, api_product_id FROM `{self.products_table}` WHERE api_source = %s AND api_product_id IN ({placeholders})"
                cursor.execute(sql, (self.api_source, *api_product_ids))
                return {str(row['api_product_id']): row['id'] for row in cursor.fetchall()}
        except Exception as e:
            self.log_message(f"プロダクトIDの取得中にエラーが発生しました: {e}", "ERROR")
            return {}

    def sync_product_relations(self, table, relations, product_id_col, entity_id_col):
        """関連テーブルを同期する (既存を削除し、新規を挿入)"""
        if not relations:
            return

        product_ids = list(relations.keys())
        if not product_ids:
            return

        self.log_message(f"{len(product_ids)} 件の {table} 関連を同期します。")
        try:
            with self.db_cursor(commit=True) as cursor:
                placeholders = ', '.join(['%s'] * len(product_ids))

                # 既存のリレーションを削除
                sql_delete = f"DELETE FROM `{table}` WHERE `{product_id_col}` IN ({placeholders})"
                cursor.execute(sql_delete, product_ids)

                # 新しいリレーションを挿入
                insert_values = []
                for product_id, entity_ids in relations.items():
                    for entity_id in entity_ids:
                        insert_values.append((product_id, entity_id))

                if insert_values:
                    sql_insert = f"INSERT INTO `{table}` (`{product_id_col}`, `{entity_id_col}`) VALUES (%s, %s)"
                    cursor.executemany(sql_insert, insert_values)

            self.log_message(f"{table} の同期が完了しました。")
        except Exception as e:
            self.log_message(f"{table} のリレーション同期中にエラーが発生しました: {e}", "CRITICAL")
            raise

    def bulk_update_raw_api_data_migrated_status(self, ids):
        """raw_api_dataテーブルのmigratedフラグとmigrated_atを更新する"""
        if not ids:
            return

        try:
            with self.db_cursor(commit=True) as cursor:
                placeholders = ', '.join(['%s'] * len(ids))
                sql_update = f"UPDATE `{self.raw_api_data_table}` SET `migrated` = 1, `migrated_at` = NOW() WHERE id IN ({placeholders})"
                cursor.execute(sql_update, ids)
            self.log_message(f"{cursor.rowcount} 件の生データレコードの移行ステータスを更新しました。")
        except Exception as e:
            self.log_message(f"生データステータス更新中にエラーが発生しました: {e}", "CRITICAL")
            raise

    def update_counts_for_all_entities(self):
        """
        products テーブルのデータに基づいて、各エンティティの product_count を更新する
        """
        self.log_message("すべてのエンティティの商品数を更新します。")

        # 単一リレーションシップテーブルの更新
        self._update_product_count('makers', 'maker_id')
        self._update_product_count('labels', 'label_id')
        self._update_product_count('series', 'series_id')
        self._update_product_count('directors', 'director_id')

        # 多対多リレーションシップテーブルの更新
        self._update_product_count_for_relations('genres', 'product_genre', 'genre_id')
        self._update_product_count_for_relations('actresses', 'product_actress', 'actress_id')

        self.log_message("すべてのエンティティの商品数更新が完了しました。", "INFO")

    def _update_product_count(self, table_name, foreign_key_column):
        """単一のリレーションを持つテーブルの product_count を更新する"""
        try:
            with self.db_cursor(commit=True) as cursor:
                # 1回のクエリで更新
                sql = f"""
                    UPDATE `{table_name}` AS t1
                    LEFT JOIN (
                        SELECT `{foreign_key_column}`, COUNT(*) AS product_count
                        FROM `products`
                        WHERE `{foreign_key_column}` IS NOT NULL
                        GROUP BY `{foreign_key_column}`
                    ) AS t2 ON t1.id = t2.`{foreign_key_column}`
                    SET t1.product_count = COALESCE(t2.product_count, 0);
                """
                cursor.execute(sql)
            self.log_message(f"{table_name} の商品数を更新しました。", "INFO")
        except Exception as e:
            self.log_message(f"テーブル '{table_name}' の商品数更新中にエラー: {e}", "ERROR")
            raise

    def _update_product_count_for_relations(self, entity_table, pivot_table, entity_id_column):
        """中間テーブル（多対多）を持つエンティティの product_count を更新する"""
        try:
            with self.db_cursor(commit=True) as cursor:
                # 1回のクエリで更新
                sql = f"""
                    UPDATE `{entity_table}` AS t1
                    LEFT JOIN (
                        SELECT `{entity_id_column}`, COUNT(*) AS product_count
                        FROM `{pivot_table}`
                        GROUP BY `{entity_id_column}`
                    ) AS t2 ON t1.id = t2.`{entity_id_column}`
                    SET t1.product_count = COALESCE(t2.product_count, 0);
                """
                cursor.execute(sql)
            self.log_message(f"{entity_table} の商品数を更新しました。", "INFO")
        except Exception as e:
            self.log_message(f"テーブル '{entity_table}' の商品数更新中にエラー: {e}", "ERROR")
            raise

    def handle_exception(self, e, message):
        self.log_message(f"{message} - エラー詳細: {e}", "CRITICAL")
        self.disconnect_db()
        sys.exit(1)
