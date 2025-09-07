# -*- coding: utf-8 -*-
# /var/www/tiper.live/python_scripts/duga_importer.py

import os
import sys
import requests
import json
import time
import logging

# リトライのためのモジュールをインポート
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# --- パス設定の修正 ---
# このスクリプトのディレクトリをパスに追加
APP_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.append(APP_ROOT)

# Laravelのプロジェクトルートをパスに追加
PROJECT_ROOT = os.path.join(APP_ROOT, '..')
sys.path.append(PROJECT_ROOT)

# --- 設定情報 ---
# API_SOURCEをどのブロックからも確実に参照できるように、一番上に定義する
API_SOURCE = 'DUGA'

# 環境変数を読み込む
try:
    from dotenv import load_dotenv
    # Laravelプロジェクトのルートにある.envファイルを読み込む
    load_dotenv(os.path.join(PROJECT_ROOT, '.env'))

    # 共通モジュールをインポート
    from config import API_CONFIG
    from db_utils import bulk_insert_or_update
except ImportError as e:
    print(f"共通モジュールのインポートに失敗しました: {e}")
    sys.exit(1)

try:
    DUGA_API_ID = API_CONFIG[API_SOURCE]['API_ID']
    DUGA_AFFILIATE_ID = API_CONFIG[API_SOURCE]['API_KEY']
    DUGA_API_URL = API_CONFIG[API_SOURCE]['API_URL']
    MAX_TOTAL_ITEMS = API_CONFIG[API_SOURCE]['TOTAL_LIMIT']
except KeyError:
    print(f"エラー: {API_SOURCE} のAPI設定が見つかりません。")
    sys.exit(1)

# データベースにまとめて保存するバッチサイズ
DB_BATCH_SIZE = 100

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

# --- リトライ設定 ---
RETRY_SETTINGS = Retry(
    total=5,
    backoff_factor=1,
    status_forcelist=[500, 502, 503, 504],
    allowed_methods=["GET"]
)
adapter = HTTPAdapter(max_retries=RETRY_SETTINGS)

http_session = requests.Session()
http_session.mount("http://", adapter)
http_session.mount("https://", adapter)

# --- ヘルパー関数 ---
def fetch_data_from_api(offset):
    """
    DUGA APIからデータを取得する。
    """
    params = {
        'version': '1.2',
        'appid': DUGA_API_ID,
        'agentid': DUGA_AFFILIATE_ID,
        'bannerid': '01',
        'hits': 100,
        'offset': offset,
        'format': 'json',
        'sort': 'new', # デフォルトはnewに戻しました
        'adult': '1'
    }

    logging.info(f"APIからデータを取得中 (offset: {offset})...")

    req = requests.Request('GET', DUGA_API_URL, params=params)
    prepared_request = req.prepare()

    # ここにURL表示を追加
    logging.info(f"リクエストURL: {prepared_request.url}")

    response = http_session.get(prepared_request.url)
    response.raise_for_status()

    return response.json()

def process_api_items(items):
    """
    APIから取得したアイテムをデータベース保存用のフォーマットに変換する。
    """
    processed_batch = []
    if items:
        logging.info(f"{len(items)} 件の商品データを取得しました。")

    for item_wrapper in items:
        if 'item' in item_wrapper and isinstance(item_wrapper['item'], dict):
            item = item_wrapper['item']
            raw_json_to_save = json.dumps(item, ensure_ascii=False)

            processed_batch.append({
                'api_source': API_SOURCE,
                'api_product_id': item.get('productid', ''),
                'raw_json_data': raw_json_to_save,
                'api_service': item.get('service_code', None),
                'api_floor': item.get('floor_code', None),
            })
    return processed_batch

# --- メインロジック ---
def main():
    """
    DUGA APIからデータを取得し、データベースに保存するメイン処理。
    """
    logging.info(f"--- {API_SOURCE} API データ取得開始 ---")
    logging.info(f"最大 {MAX_TOTAL_ITEMS} 件のデータを取得します。")

    total_fetched_items = 0
    offset = 1
    total_items_available = float('inf')
    current_batch = []

    try:
        while total_fetched_items < MAX_TOTAL_ITEMS and offset <= total_items_available:
            try:
                data = fetch_data_from_api(offset)
            except requests.exceptions.RequestException as e:
                logging.error(f"APIリクエストに失敗しました: {e}")
                logging.error("リトライ回数を超過しました。処理を終了します。")
                break
            except json.JSONDecodeError as e:
                logging.error(f"JSONデコードエラー: {e}")
                break

            if 'count' in data:
                total_items_available = int(data['count'])
                logging.debug(f"デバッグ情報：APIで利用可能な総アイテム数 -> {total_items_available} 件")

            items = data.get('items', [])
            if not items:
                logging.info("取得件数が0件になりました。データ取得を終了します。")
                break

            processed_items = process_api_items(items)
            current_batch.extend(processed_items)
            total_fetched_items += len(items)

            if len(current_batch) >= DB_BATCH_SIZE:
                logging.info(f"バッチサイズに達しました。{len(current_batch)} 件のデータをデータベースに保存中...")
                bulk_insert_or_update('raw_api_data', current_batch)
                current_batch = []

            offset += len(items)
            time.sleep(1)

        if current_batch:
            logging.info(f"\n残りの {len(current_batch)} 件のデータをデータベースに保存中...")
            bulk_insert_or_update('raw_api_data', current_batch)

    except Exception as e:
        logging.exception(f"予期せぬエラーが発生しました: {e}")

    finally:
        logging.info(f"\n--- {API_SOURCE} API データ取得完了 ---")
        logging.info(f"合計取得・処理件数: {total_fetched_items} 件")

if __name__ == "__main__":
    main()
