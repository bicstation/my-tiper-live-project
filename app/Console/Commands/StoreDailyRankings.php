<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use App\Models\Product; // 💡 Productモデルをインポート
use App\Models\ProductRanking; // 💡 新しいProductRankingモデルをインポート
use Carbon\Carbon; // 💡 日付操作のためにCarbonをインポート

class StoreDailyRankings extends Command
{
    /**
     * The name and signature of the console command.
     *
     * @var string
     */
    protected $signature = 'rankings:store-daily'; // 💡 コマンド名を分かりやすく変更

    /**
     * The console command description.
     *
     * @var string
     */
    protected $description = 'Stores the daily top products rankings based on view count.'; // 💡 説明文を具体的に変更

    /**
     * Execute the console command.
     */
    public function handle()
    {
        // 💡 実行開始をログに出力
        $this->info('Starting to store daily rankings...');

        try {
            // 1. view_countが多い順に商品を200件取得
            // with()を使って関連モデルを事前にロードし、パフォーマンスを最適化
            $products = Product::orderBy('view_count', 'desc')->take(200)->get();

            if ($products->isEmpty()) {
                $this->info('No products found to rank. Exiting.');
                return;
            }

            $currentDate = Carbon::today()->toDateString();

            // 2. 取得した商品のランキングを新しいテーブルに保存
            foreach ($products as $index => $product) {
                ProductRanking::create([
                    'product_id' => $product->api_product_id,
                    'ranking'    => $index + 1, // 順位は配列のインデックス+1
                    'date'       => $currentDate,
                ]);
            }

            // 💡 実行完了をログに出力
            $this->info('Daily rankings stored successfully!');
            $this->info('Stored ' . count($products) . ' rankings for ' . $currentDate);

        } catch (\Exception $e) {
            // 💡 エラーが発生した場合にログを出力
            $this->error('An error occurred while storing rankings: ' . $e->getMessage());
        }
    }
}
