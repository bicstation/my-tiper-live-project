<?php
// routes/api.php

use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;
use App\Http\Controllers\ProductController; // 💡 ProductControllerをインポート

Route::middleware(['throttle:60,1'])->group(function () {
    // 💡 グラフ用のAPIエンドポイント
    Route::get('/products/{api_product_id}/ranking-data', [ProductController::class, 'getRankingData']);
});
