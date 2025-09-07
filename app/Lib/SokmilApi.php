<?php
// app/Lib/SokmilApi.php
namespace App\Lib;

use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

class SokmilApi
{
    private $apiUrl;
    private $affiliateId;
    private $apiKey;

    public function __construct()
    {
        $config = config('services.api_integrations.sokmil');
        $this->apiUrl = $config['url'];
        $this->affiliateId = $config['affiliate_id'];
        $this->apiKey = $config['api_key'];
    }

    /**
     * SOKMIL APIにアイテム検索リクエストを送信する
     *
     * @param array $params
     * @return array|false
     */
    public function itemSearch(array $params)
    {
        $fullParams = array_merge([
            'affiliate_id' => $this->affiliateId,
            'api_key' => $this->apiKey,
            'output' => 'json',
        ], $params);

        $requestUrl = "{$this->apiUrl}?" . http_build_query($fullParams);

        // リクエストURLをログに出力
        Log::info('SOKMIL API Request URL: ' . $requestUrl);

        try {
            $response = Http::timeout(30)->get($this->apiUrl, $fullParams);

            if ($response->successful()) {
                return $response->json();
            } else {
                Log::error('SOKMIL API Error', [
                    'status' => $response->status(),
                    'response_body' => $response->body(),
                    'url' => $requestUrl,
                ]);
                return false;
            }
        } catch (\Exception $e) {
            Log::error('SOKMIL API Exception', [
                'message' => $e->getMessage(),
                'url' => $requestUrl,
            ]);
            return false;
        }
    }
}
