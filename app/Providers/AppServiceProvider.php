<?php

namespace App\Providers;

use Illuminate\Support\ServiceProvider;
use Illuminate\Support\Facades\Gate;

class AppServiceProvider extends ServiceProvider
{
    /**
     * Register any application services.
     */
    public function register(): void
    {
        //
    }

    /**
     * Bootstrap any application services.
     */
    public function boot(): void
    {
        // 'access-admin'という名前でゲートを定義
        Gate::define('access-admin', function ($user) {
            // ユーザーの役割が'admin'であれば、管理画面へのアクセスを許可する
            return $user->role === 'admin';
        });
    }
}
