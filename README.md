php artisan config:cache
php artisan route:cache
php artisan view:cache

php artisan cache:clear // アプリケーションキャッシュ
php artisan config:clear // 設定キャッシュ
php artisan route:clear // ルートキャッシュ
php artisan view:clear // ビューキャッシュ

1. 設定ファイルのキャッシュ
このコマンドは、すべての設定ファイルを1つのファイルにまとめてキャッシュします。本番環境へのデプロイ時に実行すると、パフォーマンスが向上します。

php artisan config:cache

一度キャッシュすると、.envファイルを変更しても反映されなくなるので注意が必要です。開発中は実行しないようにしましょう。設定ファイルを変更した場合は、再度このコマンドを実行するか、キャッシュをクリアする必要があります。

2. ルートのキャッシュ
このコマンドは、すべてのルートを単一のファイルにまとめてキャッシュします。ルートが多いアプリケーションでは、特に効果的です。

php artisan route:cache

config:cacheと同様に、ルートファイルを変更した場合は、このコマンドを再実行する必要があります。

3. ビューのキャッシュ
このコマンドは、Bladeテンプレートをコンパイル済みのPHPファイルとしてキャッシュします。これにより、リクエストごとにテンプレートをコンパイルする手間が省け、ビューの描画が高速化されます。

php artisan view:cache

こちらも、Bladeテンプレートを編集した場合は、キャッシュをクリアするか、再度このコマンドを実行する必要があります。


キャッシュをクリアする方法

php artisan cache:clear // アプリケーションキャッシュ
php artisan config:clear // 設定キャッシュ
php artisan route:clear // ルートキャッシュ
php artisan view:clear // ビューキャッシュ

APIより取得するコマンド
php artisan api:fetch-data

仕分けのコマンド
php artisan api:process-data


テーブルのマイグレーションファイルを再構築したあとに、
データベースを更新するコマンド、（データはなくなります）
php artisan migrate:fresh


UPDATE `raw_api_data` SET `migrated` = 0;
UPDATE `raw_api_data` SET `migrated` = 0 WHERE `api_source` = 'SOKMIL';

データを全て空にする。
-- テーブルからすべてのデータを削除
TRUNCATE TABLE `products`;
TRUNCATE TABLE `product_actress`;
TRUNCATE TABLE `product_author`;
TRUNCATE TABLE `product_genre`;
TRUNCATE TABLE `actresses`;
TRUNCATE TABLE `authors`;
TRUNCATE TABLE `genres`;
TRUNCATE TABLE `makers`;
TRUNCATE TABLE `labels`;
TRUNCATE TABLE `series`;
TRUNCATE TABLE `directors`;
TRUNCATE TABLE `raw_api_data`;




チャート用ジャバスクリプト

@push('scripts')
{{-- Chart.jsライブラリを読み込み --}}
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<script>
    document.addEventListener('DOMContentLoaded', function () {
        const ctx = document.getElementById('rankingChart').getContext('2d');
        const productId = "{{ $product->api_product_id }}";

        fetch(`/api/products/${productId}/ranking-data`)
            .then(response => response.json())
            .then(data => {
                const dates = Object.keys(data).sort();
                const rankings = dates.map(date => data[date].ranking);

                new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: dates,
                        datasets: [{
                            label: '日別ランキング',
                            data: rankings,
                            borderColor: 'rgb(75, 192, 192)',
                            tension: 0.1,
                            pointStyle: 'circle',
                            pointRadius: 5,
                            pointHoverRadius: 7,
                            borderWidth: 2,
                            fill: false,
                        }]
                    },
                    options: {
                        responsive: true,
                        scales: {
                            y: {
                                reverse: true, // ランキングなので、順位が小さいほど上に表示
                                title: {
                                    display: true,
                                    text: '順位'
                                },
                                beginAtZero: false
                            },
                            x: {
                                title: {
                                    display: true,
                                    text: '日付'
                                }
                            }
                        }
                    }
                });
            })
            .catch(error => {
                console.error('Error fetching ranking data:', error);
            });
    });
</script>
@endpush
