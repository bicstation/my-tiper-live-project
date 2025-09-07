<?php

use App\Http\Controllers\ProfileController;
use Illuminate\Support\Facades\Route;
use Illuminate\Support\Facades\Auth;
use App\Http\Controllers\DashboardController;
use App\Http\Controllers\Admin\DashboardController as AdminDashboardController;
use App\Http\Controllers\ProductController;
use App\Http\Controllers\PageController; // 💡 追加: PageControllerをインポート

/*
|--------------------------------------------------------------------------
| Web Routes
|--------------------------------------------------------------------------
*/

// ホームページ (トップページ)
Route::get('/', [ProductController::class, 'home'])->name('home');

// 動画一覧ページ
Route::get('/products', [ProductController::class, 'index'])->name('products.index');

// 新着動画ページ
Route::get('/products/new', [ProductController::class, 'showNew'])->name('products.new');

// 人気動画ページ
Route::get('/products/popular', [ProductController::class, 'showPopular'])->name('products.popular');

// 個別商品ページをapi_product_idに変更
Route::get('/products/{api_product_id}', [ProductController::class, 'show'])->name('products.show');


// 💡 修正箇所: カテゴリ別動画ページを一つのルートに統合
// {type}パラメータに、許可されたカテゴリ名のみが来るようにwhereInで制約を設ける
Route::get('/{type}/{api_id}', [ProductController::class, 'showByCategory'])
    ->whereIn('type', ['genres', 'actresses', 'authors', 'directors', 'labels', 'makers', 'series'])
    ->name('categories.show');

// 💡 追加: 静的ページ用のルート
Route::get('/faq', [PageController::class, 'faq'])->name('faq');
Route::get('/contact', [PageController::class, 'contact'])->name('contact');
Route::get('/terms', [PageController::class, 'terms'])->name('terms');
Route::get('/privacy', [PageController::class, 'privacy'])->name('privacy');

// 認証済みのユーザー向けルート
Route::middleware(['auth', 'verified'])->group(function () {
    Route::get('/dashboard', function () {
        if (Auth::user()->role === 'admin') {
            return redirect()->route('admin.dashboard');
        }
        return view('dashboard');
    })->name('dashboard');

    Route::get('/profile', [ProfileController::class, 'edit'])->name('profile.edit');
    Route::patch('/profile', [ProfileController::class, 'update'])->name('profile.update');
    Route::delete('/profile', [ProfileController::class, 'destroy'])->name('profile.destroy');

    Route::get('/comments', function () {
        return view('comments.index');
    })->name('comments.index');
});

// 管理者用のルーティング
Route::middleware(['auth', 'can:access-admin'])->prefix('admin')->group(function () {
    Route::get('/dashboard', [AdminDashboardController::class, 'index'])->name('admin.dashboard');
});

// Laravel Breezeの認証ルート
require __DIR__.'/auth.php';
