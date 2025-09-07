<?php
// app/Http/Controllers/RankingController.php

namespace App\Http\Controllers;

use App\Models\ProductRanking;
use Illuminate\Http\Request;
use Carbon\Carbon;

class RankingController extends Controller
{
    public function showChart(Request $request)
    {
        // 過去30日間のデータを取得
        $startDate = Carbon::now()->subDays(30);

        // 各日のランキングデータを取得
        $dailyData = ProductRanking::where('date', '>=', $startDate)
            ->with('product') // 関連する商品情報を取得
            ->orderBy('date')
            ->get()
            ->groupBy('date');

        // グラフに必要な形式にデータを整形（例: JSON）
        return response()->json($dailyData);
    }
}
