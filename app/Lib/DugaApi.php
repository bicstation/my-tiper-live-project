<?php

namespace App\Lib;

use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

class DugaApi
{
    private $apiUrl;
    private $apiId;
    private $apiKey;
    private $bannerId;

    public function __construct()
    {
        $config = config('services.api_integrations.duga');
        $this->apiUrl = $config['url'];
        $this->apiId = $config['api_id'];
        $this->apiKey = $config['api_key'];
        $this->bannerId = $config['banner_id'];
    }

    /**
     * DUGA APIにアイテム検索リクエストを送信する
     *
     * @param array $params
     * @return array|false
     */
    public function itemSearch(array $params)
    {
        $fullParams = array_merge([
            'appid' => $this->apiKey,
            'agentid' => $this->apiId,
            'bannerid' => $this->bannerId,
            'version' => '1.2',
            'adult' => 1,
            'format' => 'json',
        ], $params);

        $requestUrl = "{$this->apiUrl}?" . http_build_query($fullParams);

        // リクエストURLをログに出力
        Log::info('DUGA API Request URL: ' . $requestUrl);

        try {
            $response = Http::timeout(30)->get($this->apiUrl, $fullParams);

            if ($response->successful()) {
                return $response->json();
            } else {
                Log::error('DUGA API Error', [
                    'status' => $response->status(),
                    'response_body' => $response->body(),
                    'url' => $requestUrl,
                ]);
                return false;
            }
        } catch (\Exception $e) {
            Log::error('DUGA API Exception', [
                'message' => $e->getMessage(),
                'url' => $requestUrl,
            ]);
            return false;
        }
    }
}
