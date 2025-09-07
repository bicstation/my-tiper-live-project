<?php

namespace App\Http\Controllers;

use App\Models\Product;
use App\Models\Genre;
use App\Models\Actress;
use App\Models\Author;
use App\Models\Director;
use App\Models\Label;
use App\Models\Maker;
use App\Models\Series;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Cache;
use App\Models\ProductRanking; // 💡 ProductRankingモデルをインポート
use Carbon\Carbon;

class ProductController extends BaseController
{
    /**
     * Display a listing of the products.
     *
     * @return \Illuminate\View\View
     */
    public function index()
    {
        $products = Product::with(['genres', 'actresses'])
            ->orderBy('release_date', 'desc')
            ->paginate(18);

        $sidebarData = $this->getSidebarData();

        return view('products.index', array_merge(['products' => $products], $sidebarData));
    }

    /**
     * トップページ（home.blade.php）を表示するメソッド
     *
     * @return \Illuminate\View\View
     */
    public function home()
    {
        $products = Product::with(['genres', 'actresses'])
            ->orderBy('created_at', 'desc')
            ->paginate(18);

        $sidebarData = $this->getSidebarData();

        return view('home', array_merge(['products' => $products], $sidebarData));
    }

    /**
     * カテゴリごとの動画一覧を表示するメソッド
     * 汎用的なメソッドとして、{type}と{api_id}を受け取る
     *
     * @param string $type
     * @param string $api_id
     * @return \Illuminate\View\View
     */
    public function showByCategory($type, $api_id)
    {
        $model = null;

        switch ($type) {
            case 'genres':
                $model = Genre::class;
                break;
            case 'actresses':
                $model = Actress::class;
                break;
            case 'authors':
                $model = Author::class;
                break;
            case 'directors':
                $model = Director::class;
                break;
            case 'labels':
                $model = Label::class;
                break;
            case 'makers':
                $model = Maker::class;
                break;
            case 'series':
                $model = Series::class;
                break;
            default:
                abort(404);
        }

        $category = $model::where('api_id', $api_id)->firstOrFail();
        $products = $category->products()->with(['genres', 'actresses'])->orderBy('release_date', 'desc')->paginate(18);
        $sidebarData = $this->getSidebarData();

        return view('products.index', array_merge([
            'products' => $products,
            'category' => $category,
        ], $sidebarData));
    }

    /**
     * 個別商品ページを表示するメソッド
     *
     * @param string $api_product_id
     * @return \Illuminate\View\View
     */
    public function show($api_product_id)
    {
        $product = Product::where('api_product_id', $api_product_id)
            ->with(['genres', 'actresses', 'authors', 'director', 'maker', 'label', 'series'])
            ->firstOrFail();

        // 💡 修正箇所: view_countをインクリメントする
        $product->increment('view_count');

        $relatedProducts = Product::whereHas('genres', function ($query) use ($product) {
            $query->whereIn('id', $product->genres->pluck('id'));
        })
            ->with(['genres', 'actresses'])
            ->where('id', '!=', $product->id)
            ->inRandomOrder()
            ->limit(6)
            ->get();

        $sidebarData = $this->getSidebarData();

        return view('products.show', array_merge([
            'product' => $product,
            'relatedProducts' => $relatedProducts,
        ], $sidebarData));
    }


    /**
     * 過去のランキングデータをJSONで返す（グラフ用）
     *
     * @param string $api_product_id
     * @return \Illuminate\Http\JsonResponse
     */
    public function getRankingData($api_product_id)
    {
        $startDate = Carbon::now()->subDays(30);

        // 過去30日間のランキングデータを取得
        $rankingData = ProductRanking::where('product_id', $api_product_id)
            ->where('date', '>=', $startDate)
            ->orderBy('date', 'asc')
            ->get();

        // 💡 チャート描画用にデータを整形
        $chartData = $rankingData->mapWithKeys(function ($item) {
            return [$item->date->format('Y-m-d') => [
                'ranking' => $item->ranking,
            ]];
        });

        return response()->json($chartData);
    }


    /**
     * 人気動画ページを表示するメソッド
     *
     * @return \Illuminate\View\View
     */
    public function showPopular()
    {
        $products = Product::with(['genres', 'actresses'])
            ->orderBy('view_count', 'desc')
            ->paginate(18);

        $sidebarData = $this->getSidebarData();

        return view('products.popular', array_merge(['products' => $products], $sidebarData));
    }

    /**
     * 新着動画ページを表示するメソッド
     *
     * @return \Illuminate\View\View
     */
    public function showNew()
    {
        $products = Product::with(['genres', 'actresses'])
            ->orderBy('release_date', 'desc')
            ->paginate(18);

        $sidebarData = $this->getSidebarData();

        return view('products.new', array_merge(['products' => $products], $sidebarData));
    }
}
