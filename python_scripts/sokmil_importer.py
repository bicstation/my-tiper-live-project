#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# /var/www/tiper.live/python_scripts/sokmil_importer.py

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
APP_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.append(APP_ROOT)
PROJECT_ROOT = os.path.join(APP_ROOT, '..')
sys.path.append(PROJECT_ROOT)

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(PROJECT_ROOT, '.env'))
    from python_scripts.config import API_CONFIG
    # 単一レコードを挿入するための新しい関数が必要
    from python_scripts.db_utils import bulk_insert_or_update, insert_single_record
except ImportError as e:
    print(f"共通モジュールのインポートに失敗しました: {e}", file=sys.stderr)
    sys.exit(1)

# --- 設定情報 ---
API_SOURCE = 'SOKMIL'
try:
    SOKMIL_API_KEY = API_CONFIG[API_SOURCE]['API_KEY']
    SOKMIL_AFFILIATE_ID = API_CONFIG[API_SOURCE]['AFFILIATE_ID']
    SOKMIL_API_URL = 'https://api.sokmil-ad.com/api/v1/Item'
    MAX_TOTAL_ITEMS = API_CONFIG[API_SOURCE]['TOTAL_LIMIT']
except KeyError:
    print(f"エラー: {API_SOURCE} のAPI設定が見つかりません。", file=sys.stderr)
    sys.exit(1)

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

# APIリクエストのリトライ設定
MAX_API_RETRIES = 3
RETRY_DELAY_SECONDS = 5
RETRY_SETTINGS = Retry(
    total=MAX_API_RETRIES,
    backoff_factor=RETRY_DELAY_SECONDS,
    status_forcelist=[500, 502, 503, 504],
    allowed_methods=["GET"]
)
adapter = HTTPAdapter(max_retries=RETRY_SETTINGS)

http_session = requests.Session()
http_session.mount("http://", adapter)
http_session.mount("https://", adapter)

# --- ヘルパー関数 ---
def fetch_data_from_api(offset):
    params = {
        'api_key': SOKMIL_API_KEY,
        'affiliate_id': SOKMIL_AFFILIATE_ID,
        'output': 'json',
        'hits': 100,
        'offset': offset,
        'sort': 'date',
        'category': 'av'
    }
    logging.info(f"APIからデータを取得中 (offset: {offset})...")
    req = requests.Request('GET', SOKMIL_API_URL, params=params)
    prepared_request = req.prepare()
    logging.debug(f"リクエストURL: {prepared_request.url}")
    response = http_session.get(prepared_request.url, timeout=30)
    response.raise_for_status()
    return response.json()

# --- メインロジック ---
def main():
    logging.info(f"--- {API_SOURCE} API データ取得開始 ---")
    logging.info(f"最大 {MAX_TOTAL_ITEMS} 件のデータを取得します。")

    total_fetched_items = 0
    offset = 1

    try:
        while total_fetched_items < MAX_TOTAL_ITEMS:
            data = None
            try:
                data = fetch_data_from_api(offset)
            except (requests.exceptions.RequestException, json.JSONDecodeError) as e:
                logging.error(f"APIリクエストに失敗しました - エラー: {e}")
                logging.error("リトライ回数を超過しました。次のオフセットに進みます。")
                offset += 100
                continue

            items = data.get('result', {}).get('items', [])
            num_items = len(items)

            if num_items == 0:
                logging.info("取得件数が0件になりました。データ取得を終了します。")
                break

            processed_data = {
                'api_source': API_SOURCE,
                'api_product_id': f"{API_SOURCE}-{offset}", # ユニークなIDを再度使用
                'raw_json_data': json.dumps(data, ensure_ascii=False),
                'api_service': None,
                'api_floor': 'av',
            }

            # APIレスポンスごとにデータベースに直接保存
            insert_single_record('raw_api_data', processed_data)
            logging.info(f"APIレスポンスをデータベースに直接保存しました。 (処理件数: {num_items} / 累計: {total_fetched_items})")

            total_fetched_items += num_items
            offset += num_items
            time.sleep(1)

    except Exception as e:
        logging.exception(f"予期せぬエラーが発生しました: {e}")

    finally:
        logging.info(f"\n--- {API_SOURCE} API データ取得完了 ---")
        logging.info(f"合計取得・処理件数: {total_fetched_items} 件")

if __name__ == "__main__":
    main()
