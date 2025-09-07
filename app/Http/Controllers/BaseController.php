<?php
// app/Http/Controllers/BaseController.php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use Illuminate\Support\Facades\Cache;
use App\Models\Genre;
use App\Models\Actress;
use App\Models\Author;
use App\Models\Director;
use App\Models\Label;
use App\Models\Maker;
use App\Models\Series;

class BaseController extends Controller
{
    /**
     * サイドバーに表示するデータをキャッシュから取得する
     *
     * @return array
     */
    protected function getSidebarData()
    {
        return Cache::remember('sidebar_data', now()->addHours(24), function () {
            return [
                'genres' => Genre::orderBy('product_count', 'desc')->take(20)->get(),
                'actresses' => Actress::orderBy('product_count', 'desc')->take(20)->get(),
                'authors' => Author::orderBy('product_count', 'desc')->take(20)->get(),
                'directors' => Director::orderBy('product_count', 'desc')->take(20)->get(),
                'labels' => Label::orderBy('product_count', 'desc')->take(20)->get(),
                'makers' => Maker::orderBy('product_count', 'desc')->take(20)->get(),
                'series' => Series::orderBy('product_count', 'desc')->take(20)->get(),
            ];
        });
    }
}
