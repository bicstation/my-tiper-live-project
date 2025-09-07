<?php

return [

    /*
    |--------------------------------------------------------------------------
    | Third Party Services
    |--------------------------------------------------------------------------
    |
    | This file is for storing the credentials for third party services such
    | as Mailgun, Postmark, AWS and more. This file provides the de facto
    | location for this type of information, allowing packages to have
    | a conventional file to locate the various service credentials.
    |
    */

    'postmark' => [
        'token' => env('POSTMARK_TOKEN'),
    ],

    'resend' => [
        'key' => env('RESEND_KEY'),
    ],

    'ses' => [
        'key' => env('AWS_ACCESS_KEY_ID'),
        'secret' => env('AWS_SECRET_ACCESS_KEY'),
        'region' => env('AWS_DEFAULT_REGION', 'us-east-1'),
    ],

    'slack' => [
        'notifications' => [
            'bot_user_oauth_token' => env('SLACK_BOT_USER_OAUTH_TOKEN'),
            'channel' => env('SLACK_BOT_USER_DEFAULT_CHANNEL'),
        ],
    ],

    /*
    |--------------------------------------------------------------------------
    | Custom API Integrations
    |--------------------------------------------------------------------------
    |
    | This section holds the configuration for custom API integrations like
    | Duga, Sokmil, and Fanza. Credentials and API-specific parameters
    | are stored here, read from the .env file.
    |
    */

    'api_integrations' => [
        'duga' => [
        'url' => env('DUGA_API_URL', 'http://affapi.duga.jp/search'),
        'api_id' => env('DUGA_API_ID'),
        'api_key' => env('DUGA_API_KEY'),
        'version' => '1.2',
        'banner_id' => '01',
        'adult' => 1,
        'format' => 'json',
        'hits' => env('DUGA_HITS', 100),
        'sort' => env('DUGA_SORT', 'new'),
        'total_limit' => env('DUGA_TOTAL_LIMIT', 1000),
        ],

        'sokmil' => [
            'url' => env('SOKMIL_API_URL', 'https://api.sokmil-ad.com/api/v1/Item'),
            'affiliate_id' => env('SOKMIL_AFFILIATE_ID'),
            'api_key' => env('SOKMIL_API_KEY'),
            'output' => env('SOKMIL_OUTPUT', 'json'),
            'hits' => env('SOKMIL_HITS', 100),
            'sort' => env('SOKMIL_SORT', 'date'),
            'total_limit' => env('SOKMIL_TOTAL_LIMIT', 1000),
        ],

        'fanza' => [
            // 'url' => 'https://api.dmm.com/affiliate/v3/ItemList',
            'url' => env('FANZA_API_URL'),
            'version' => '3.00',
            'api_id' => env('FANZA_API_ID'),
            'affiliate_id' => env('FANZA_AFFILIATE_ID'),
            'site' => 'FANZA',
            'hits' => 100,
            'sort' => 'date',
            'total_limit' => env('FANZA_TOTAL_LIMIT', 1000),
            'targets' => [
                // 動画 (digital)
                ['service' => 'digital', 'floor' => 'videoa'],
                ['service' => 'digital', 'floor' => 'videoc'],
                ['service' => 'digital', 'floor' => 'nikkatsu'],
                ['service' => 'digital', 'floor' => 'anime'],
                // 月額動画 (monthly) - コメントアウト
                ['service' => 'monthly', 'floor' => 'premium'],
                ['service' => 'monthly', 'floor' => 'vr'],
                ['service' => 'monthly', 'floor' => 'standard'],
                // 通販 (mono)
                ['service' => 'mono', 'floor' => 'dvd'],
                ['service' => 'mono', 'floor' => 'goods'],
                ['service' => 'mono', 'floor' => 'anime'],
                ['service' => 'mono', 'floor' => 'pcgame'],
                ['service' => 'mono', 'floor' => 'book'],
                // アダルトPCゲーム (pcgame)
                ['service' => 'pcgame', 'floor' => 'digital_pcgame'],
                // 同人 (doujin)
                ['service' => 'doujin', 'floor' => 'digital_doujin'],
                // FANZAブックス (ebook) - コメントアウト
                ['service' => 'ebook', 'floor' => 'comic'],
                ['service' => 'ebook', 'floor' => 'novel'],
                ['service' => 'ebook', 'floor' => 'photo'],
            ],
        ],
    ],
];
