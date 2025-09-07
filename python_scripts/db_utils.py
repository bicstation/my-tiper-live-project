import pymysql
import pymysql.cursors
import os
from dotenv import load_dotenv

# .envファイルを読み込む
load_dotenv()

def get_db_connection():
    """
    データベース接続を確立し、コネクションオブジェクトを返す
    """
    return pymysql.connect(
        host=os.getenv('DB_HOST'),
        user=os.getenv('DB_USERNAME'),
        password=os.getenv('DB_PASSWORD'),
        db=os.getenv('DB_DATABASE'),
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

def bulk_insert_or_update(table_name, data):
    """
    指定されたテーブルにデータを一括で挿入または更新する
    """
    if not data:
        return

    with get_db_connection() as pdo:
        try:
            with pdo.cursor() as cursor:
                if not isinstance(data, list) or not data or not isinstance(data[0], dict):
                    print("データ形式が不正です。辞書のリストではありません。")
                    return

                columns = list(data[0].keys())
                column_list = ', '.join([f"`{col}`" for col in columns])
                placeholders = ', '.join(['%s'] * len(columns))
                update_list = ', '.join([f"`{col}` = VALUES(`{col}`)" for col in columns])

                sql = f"INSERT INTO `{table_name}` ({column_list}) VALUES ({placeholders}) ON DUPLICATE KEY UPDATE {update_list}"
                data_values = [tuple(item.values()) for item in data]

                cursor.executemany(sql, data_values)
            pdo.commit()
            print(f"データベースに {len(data)} 件のデータを正常に保存しました。")
        except pymysql.MySQLError as e:
            pdo.rollback()
            print(f"データベースエラーが発生しました: {e}")
        except Exception as e:
            pdo.rollback()
            print(f"bulk_insert_or_update::予期せぬエラーが発生しました: {e}")

def insert_single_record(table_name, data):
    """
    指定されたテーブルに単一のレコードを挿入する。
    重複キーエラーが発生する可能性があるため注意。
    """
    if not isinstance(data, dict):
        print("データ形式が不正です。辞書ではありません。")
        return

    with get_db_connection() as pdo:
        try:
            with pdo.cursor() as cursor:
                columns = list(data.keys())
                column_list = ', '.join([f"`{col}`" for col in columns])
                placeholders = ', '.join(['%s'] * len(columns))
                sql = f"INSERT INTO `{table_name}` ({column_list}) VALUES ({placeholders})"

                cursor.execute(sql, tuple(data.values()))
            pdo.commit()
            print(f"データベースに1件のデータを正常に保存しました。")
        except pymysql.MySQLError as e:
            pdo.rollback()
            # 重複キーエラーを無視
            if e.args[0] == 1062:
                print(f"重複キーエラーが発生しました。レコードはスキップされます。")
            else:
                print(f"データベースエラーが発生しました: {e}")
        except Exception as e:
            pdo.rollback()
            print(f"insert_single_record::予期せぬエラーが発生しました: {e}")
