#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# /var/www/tiper.live/python_scripts/fanza_importer.py

import os
import sys
import requests
import json
import time
import logging
from datetime import datetime

# --- パス設定の修正 ---
# スクリプトのディレクトリを取得
APP_ROOT = os.path.dirname(os.path.abspath(__file__))
# プロジェクトのルートディレクトリを定義
PROJECT_ROOT = os.path.join(APP_ROOT, '..')
sys.path.append(APP_ROOT)
sys.path.append(PROJECT_ROOT)

# 共通モジュールを読み込む
try:
    from config import API_CONFIG
    from db_utils import bulk_insert_or_update
    from dotenv import load_dotenv
    load_dotenv(os.path.join(PROJECT_ROOT, '.env'))

        # --- 以下のデバッグ行を追加してください ---
    print("--- デバッグ情報 ---")
    print(f".envファイルのパス: {os.path.join(PROJECT_ROOT, '.env')}")
    print(f"環境変数 FANZA_TOTAL_LIMIT の値: {os.getenv('FANZA_TOTAL_LIMIT')}")
    print(f"環境変数 FANZA_API_ID の値: {os.getenv('FANZA_API_ID')}")
    print("--- デバッグ情報終了 ---")

except ImportError as e:
    print(f"共通モジュールのインポートに失敗しました: {e}")
    sys.exit(1)

# --- ロギング設定 ---
LOG_DIR = os.path.join(PROJECT_ROOT, 'storage', 'logs')
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)
LOG_FILE = os.path.join(LOG_DIR, 'fanza_importer.log')

# ロガーを設定
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
def log_message(message, level='INFO'):
    if level == 'INFO':
        logging.info(message)
    elif level == 'WARNING':
        logging.warning(message)
    elif level == 'ERROR':
        logging.error(message)
    print(message)

# --- 設定情報 ---
API_SOURCE = 'FANZA'
FANZA_API_ID = os.getenv('FANZA_API_ID') or API_CONFIG[API_SOURCE]['API_ID']
FANZA_AFFILIATE_ID = os.getenv('FANZA_AFFILIATE_ID') or API_CONFIG[API_SOURCE]['AFFILIATE_ID']

# 取得したいサービスとフロアのリスト
TARGET_SERVICES_AND_FLOORS = {
    'digital': ['videoa', 'videoc', 'nikkatsu', 'anime'],
    'monthly': ['premium', 'vr', 'standard'],
    'mono': ['dvd', 'goods', 'anime', 'pcgame', 'book'],
    'pcgame': ['digital_pcgame'],
    'doujin': ['digital_doujin'],
    'ebook': ['comic', 'novel', 'photo'],
}

# データベースにまとめて保存するバッチサイズ
DB_BATCH_SIZE = 100

# 各フロアから取得する最大アイテム数
MAX_TOTAL_ITEMS_PER_FLOOR = int(os.getenv('FANZA_TOTAL_LIMIT')) or API_CONFIG[API_SOURCE]['TOTAL_LIMIT']

# --- メインロジック ---

def main():
    """
    FANZA APIから商品データを取得し、raw_api_dataテーブルに保存する
    """
    log_message(f"--- {API_SOURCE} API データ取得開始 ---")
    log_message(f"各フロアから最大 {MAX_TOTAL_ITEMS_PER_FLOOR} 件のデータを取得します。")

    total_fetched_items_all_floors = 0

    try:
        for service_code, floor_codes in TARGET_SERVICES_AND_FLOORS.items():
            for current_floor in floor_codes:
                log_message(f"\n--- サービス: {service_code}, フロア: {current_floor} のデータ取得開始 ---")

                total_fetched_items_current_floor = 0
                offset = 1
                total_items_available = float('inf')
                current_batch = []

                while total_fetched_items_current_floor < MAX_TOTAL_ITEMS_PER_FLOOR and offset <= total_items_available:
                    params = {
                        'api_id': FANZA_API_ID,
                        'affiliate_id': FANZA_AFFILIATE_ID,
                        'site': 'FANZA',
                        'hits': 100,
                        'offset': offset,
                        'service': service_code,
                        'floor': current_floor,
                        'sort': 'date',
                    }

                    log_message(f"{API_SOURCE} API からデータを取得中 (サービス: {service_code}, フロア: {current_floor}, offset: {offset})...")

                    url = 'https://api.dmm.com/affiliate/v3/ItemList'
                    req = requests.Request('GET', url, params=params)
                    prepared_request = req.prepare()

                    try:
                        response = requests.get(prepared_request.url, timeout=30)
                        response.raise_for_status()
                        data = response.json()
                    except requests.exceptions.RequestException as e:
                        log_message(f"APIリクエストに失敗しました。URL: {prepared_request.url}, エラー: {e}", "ERROR")
                        break
                    except json.JSONDecodeError as e:
                        log_message(f"JSONデコードエラー: {e}", "ERROR")
                        log_message(f"取得したレスポンス: {response.text[:200]}...", "ERROR")
                        break

                    if 'result' not in data or 'status' not in data['result'] or data['result']['status'] != 200:
                        log_message("APIレスポンスに有効なデータが含まれていません。", "WARNING")
                        break

                    if 'total_count' in data['result']:
                        total_items_available = int(data['result']['total_count'])
                        log_message(f"このフロア ({current_floor}) で利用可能な総アイテム数: {total_items_available} 件")

                    items = data['result'].get('items', [])

                    if not items:
                        log_message("取得件数が0件になりました。データ取得を終了します。")
                        break

                    log_message(f"{len(items)} 件の商品データを取得しました。")

                    for item in items:
                        raw_json_to_save = json.dumps(item, ensure_ascii=False)

                        current_batch.append({
                            'api_source': API_SOURCE,
                            'api_product_id': str(item.get('content_id', '')),
                            'raw_json_data': raw_json_to_save,
                            'api_service': service_code,
                            'api_floor': current_floor,
                            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                            'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        })

                    total_fetched_items_current_floor += len(items)
                    total_fetched_items_all_floors += len(items)

                    if len(current_batch) >= DB_BATCH_SIZE:
                        bulk_insert_or_update('raw_api_data', current_batch)
                        current_batch = []
                        log_message(f"データベースに {DB_BATCH_SIZE} 件のデータを保存しました。")

                    offset += len(items)
                    time.sleep(1) # API制限回避のため

                # ループ終了後、残りのデータを保存
                if current_batch:
                    log_message(f"残りの {len(current_batch)} 件のデータをデータベースに保存中...")
                    bulk_insert_or_update('raw_api_data', current_batch)
                    log_message(f"残りのデータを保存しました。")

                log_message(f"--- サービス: {service_code}, フロア: {current_floor} のデータ取得完了 (合計: {total_fetched_items_current_floor} 件) ---")

    except Exception as e:
        log_message(f"予期せぬエラーが発生しました: {e}", "ERROR")

    finally:
        log_message(f"\n--- {API_SOURCE} API データ取得完了 (全フロア 合計: {total_fetched_items_all_floors} 件) ---")

if __name__ == "__main__":
    main()
