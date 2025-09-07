# -*- coding: utf-8 -*-
# /var/www/tiper.live/python_scripts/config.py

import os

# os.environから環境変数を読み込む
# dotenvがすでに.envファイルを読み込んでいることを前提とする

# データベース設定
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "127.0.0.1"),
    "port": int(os.environ.get("DB_PORT", 3306)),
    "user": os.environ.get("DB_USERNAME"),
    "password": os.environ.get("DB_PASSWORD"),
    "database": os.environ.get("DB_DATABASE"),
    "charset": "utf8mb4"
}

# API設定
API_CONFIG = {
    "DUGA": {
        "API_URL": os.environ.get("DUGA_API_URL"),
        "API_ID": os.environ.get("DUGA_API_ID"),
        "API_KEY": os.environ.get("DUGA_API_KEY"),
        "HITS": int(os.environ.get("DUGA_HIT", 100)),
        "TOTAL_LIMIT": int(os.environ.get("DUGA_API_TOTAL_LIMIT", 5000))
    },
    "SOKMIL": {
        "API_URL": os.environ.get("SOKMIL_API_URL"),
        "AFFILIATE_ID": os.environ.get("SOKMIL_AFFILIATE_ID"),
        "API_KEY": os.environ.get("SOKMIL_API_KEY"),
        "OUTPUT": os.environ.get("SOKMIL_OUTPUT"),
        "HITS": int(os.environ.get("SOKMIL_HITS", 100)),
        "SORT": os.environ.get("SOKMIL_SORT"),
        "TOTAL_LIMIT": int(os.environ.get("SOKMIL_TOTAL_LIMIT", 5000))
    },
    "FANZA": {
        "API_URL": os.environ.get("FANZA_API_URL"),
        "API_ID": os.environ.get("FANZA_API_ID"),
        "AFFILIATE_ID": os.environ.get("FANZA_AFFILIATE_ID"),
        "SITE": os.environ.get("FANZA_SITE"),
        "HITS": int(os.environ.get("FANZA_HITS", 100)),
        "SORT": os.environ.get("FANZA_SORT"),
        "TOTAL_LIMIT": int(os.environ.get("FANZA_TOTAL_LIMIT", 5000)),
        "RAW_TABLE": 'raw_api_data'
    }
}

# データベースのテーブル名設定
DB_TABLES = {
    'PRODUCTS_TABLE': 'products',
    'GENRES_TABLE': 'genres',
    'ACTRESSES_TABLE': 'actresses',
    'AUTHORS_TABLE': 'authors',
    'MAKERS_TABLE': 'makers',
    'LABELS_TABLE': 'labels',
    'SERIES_TABLE': 'series',
    'DIRECTORS_TABLE': 'directors',
    'PRODUCT_GENRES_TABLE': 'product_genre',
    'PRODUCT_ACTORS_TABLE': 'product_actress',
    'PRODUCT_AUTHORS_TABLE': 'product_author'
}
