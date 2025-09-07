<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use Spatie\Sitemap\SitemapGenerator;
use Spatie\Sitemap\Tags\Url;

class GenerateSitemap extends Command
{
    protected $signature = 'sitemap:generate';
    protected $description = 'Generate the sitemap.';

    public function handle()
    {
        // SitemapGeneratorをインスタンス化
        $sitemap = SitemapGenerator::create(config('app.url'))
            ->getSitemap();

        // データベースからURLを動的に追加
        \App\Models\Product::all()->each(function (\App\Models\Product $product) use ($sitemap) {
            $sitemap->add(
                Url::create(route('products.show', $product->api_product_id))
                    ->setLastModificationDate($product->updated_at) // 更新日を設定
                    ->setChangeFrequency(Url::CHANGE_FREQUENCY_WEEKLY) // 更新頻度を設定
                    ->setPriority(0.8) // 優先度を設定
            );
        });

        // 生成したSitemapをpublicディレクトリに保存
        $sitemap->writeToFile(public_path('sitemap.xml'));
    }
}
