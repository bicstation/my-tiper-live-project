@extends('layouts.app')

@section('title', '動画一覧')

@section('header')
    @include('partials._breadcrumbs', [
        'breadcrumbs' => [
            ['label' => 'ホーム', 'url' => route('home')],
            ['label' => '動画一覧', 'url' => route('products.index')],
        ],
    ])
@endsection

@section('content')
    <div class="mb-8">
        <h2 class="text-2xl font-bold text-gray-900 mb-4">
            AV動画
            @if (isset($category))
                [{{ $category->name }}]
            @else
                [すべて]
            @endif
            一覧
        </h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6 gap-6">
            @if (isset($products) && $products->isNotEmpty())
                @foreach ($products as $product)
                    <div
                        class="block bg-white shadow-md hover:shadow-lg rounded-lg overflow-hidden transition-all duration-300 transform hover:-translate-y-1 relative">
                        {{-- サンプル動画の有無を表示 --}}
                        @if ($product->sample_movie_url)
                            <div
                                class="absolute top-2 left-2 bg-indigo-600 text-white text-xs font-bold px-2 py-1 rounded-full z-10">
                                サンプル有</div>
                        @endif

                        {{-- 画像部分（上部） --}}
                        <a href="{{ route('products.show', $product->api_product_id) }}">
                            @if ($product->main_image_url)
                                <img class="w-full h-48 object-cover" src="{{ $product->main_image_url }}"
                                    alt="{{ $product->title }} サムネイル"
                                    onerror="this.onerror=null;this.src='{{ asset('images/default-avatar.webp') }}';">
                            @else
                                <img class="w-full h-48 object-cover" src="{{ asset('images/default-avatar.webp') }}"
                                    alt="画像なし">
                            @endif
                        </a>

                        {{-- 詳細情報部分（下部） --}}
                        <div class="p-4">
                            <div class="flex justify-between items-center mb-2">
                                <span
                                    class="text-xs font-semibold text-gray-500 uppercase tracking-wide">{{ $product->api_source }}</span>
                                <a href="{{ route('products.show', $product->api_product_id) }}"
                                    class="text-xs text-indigo-600 hover:underline">詳細</a>
                            </div>

                            <h3 class="text-md font-semibold text-gray-800 truncate mb-1">{{ $product->title }}</h3>


                            <div class="mt-2 mb-2">
                                @if ($product->genres)
                                    <div class="gap-1">
                                        <span class="text-xs font-semibold text-gray-700">ジャンル：</span>
                                        @forelse ($product->genres as $genre)
                                            <a href="{{ route('categories.show', ['type' => 'genres', 'api_id' => $genre->api_id]) }}"
                                                class="text-xs bg-indigo-100 text-indigo-800 px-2 py-1 rounded-full hover:bg-indigo-200 transition-colors duration-200">{{ $genre->name }}</a>
                                        @empty
                                        @endforelse
                                    </div>
                                @endif
                                @if ($product->actresses)
                                    <div class="gap-1 mt-1">
                                        <span class="text-xs font-semibold text-gray-700">女優：</span>
                                        @forelse ($product->actresses as $actress)
                                            <a href="{{ route('categories.show', ['type' => 'actresses', 'api_id' => $actress->api_id]) }}"
                                                class="text-xs bg-pink-100 text-pink-800 px-2 py-1 rounded-full hover:bg-pink-200 transition-colors duration-200">{{ $actress->name }}</a>
                                        @empty
                                        @endforelse
                                    </div>
                                @endif
                            </div>



                            <div class="flex justify-between items-center text-sm font-medium text-gray-700 mt-2">
                                <span>価格: <span
                                        class="text-indigo-600 font-bold">¥{{ number_format($product->price) }}</span></span>
                                <span>
                                    <span class="text-yellow-500">★</span>
                                    {{ number_format($product->average_rating, 1) ?? 'N/A' }}
                                </span>
                            </div>
                        </div>
                    </div>
                @endforeach
            @else
                <p>動画がまだ登録されていません。</p>
            @endif
        </div>
    </div>

    {{-- ページネーションリンクを追加 --}}
    <div class="mt-8">
        {{ $products->links() }}
    </div>
@endsection
