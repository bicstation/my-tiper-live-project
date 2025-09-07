<?php
// app/Lib/FanzaApi.php

namespace App\Lib;

class FanzaApi
{
    private $apiId;
    private $affiliateId;
    private $apiUrl;

    public function __construct()
    {
        $this->apiUrl = config('services.api_integrations.fanza.url');
    }

    public function setApiId(string $apiId): void
    {
        $this->apiId = $apiId;
    }

    public function setAffiliateId(string $affiliateId): void
    {
        $this->affiliateId = $affiliateId;
    }

    /**
     * FANZA APIにアイテム検索リクエストを送信する
     *
     * @param array $params
     * @return array|false
     */
    public function itemSearch(array $params)
    {
        // (省略) itemSearchメソッドの修正済みコード
        $fullParams = array_merge([
            'api_id' => $this->apiId,
            'affiliate_id' => $this->affiliateId,
            'output' => 'json',
        ], $params);

        $queryString = http_build_query($fullParams);
        $url = "{$this->apiUrl}?{$queryString}";

        $ch = curl_init();
        curl_setopt($ch, CURLOPT_URL, $url);
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch, CURLOPT_TIMEOUT, 30);

        $response = curl_exec($ch);
        $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);

        if (curl_errno($ch) || $httpCode !== 200) {
            error_log("cURL Error: " . curl_error($ch) . " HTTP Code: " . $httpCode . " URL: " . $url);
            curl_close($ch);
            return false;
        }

        curl_close($ch);

        $decodedResponse = json_decode($response, true);

        if (json_last_error() !== JSON_ERROR_NONE) {
            error_log("JSON Decode Error: " . json_last_error_msg() . " Response: " . $response);
            return false;
        }

        return $decodedResponse;
    }
} // ← この閉じ括弧が重要です
