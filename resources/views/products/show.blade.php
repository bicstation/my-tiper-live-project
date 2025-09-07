@extends('layouts.app')

@section('title', $product->title)
@section('description', \Illuminate\Support\Str::limit($product->description, 160))
@section('canonical', route('products.show', $product->api_product_id))
@section('og_type', 'article')
@section('og_title', $product->title)
@section('og_description', \Illuminate\Support\Str::limit($product->description, 160))
@section('og_image', $product->main_image_url)


@section('header')
    @include('partials._breadcrumbs', ['breadcrumbs' => [
        ['label' => 'ホーム', 'url' => route('home')],
        ['label' => '動画一覧', 'url' => route('products.index')],
        ['label' => $product->title, 'url' => route('products.show', $product->api_product_id)]
    ]])
@endsection

@section('content')
    <div class="bg-white shadow-sm rounded-lg p-6 mb-6">
        <div class="flex flex-col lg:flex-row gap-6">
            <div class="lg:w-2/3">
                {{-- 動画プレイヤーエリア --}}
                <div class="aspect-w-16 aspect-h-9 bg-gray-900 rounded-lg overflow-hidden mb-4">
                    @if ($product->sample_movie_url)
                        {{-- sample_movie_urlがあれば動画プレイヤーを表示 --}}
                        <iframe class="w-full h-full" src="{{ $product->sample_movie_url }}" frameborder="0" allowfullscreen></iframe>
                    @elseif ($product->main_image_url)
                        {{-- 動画がなければメイン画像を表示 --}}
                        <img class="w-full h-full object-cover"
                             src="{{ $product->main_image_url }}"
                             alt="{{ $product->title }}"
                             onerror="this.onerror=null;this.src='{{ asset('images/default-image.jpg') }}';"
                        >
                    @else
                        {{-- メイン画像もなければデフォルト画像を表示 --}}
                        <img class="w-full h-full object-cover" src="{{ asset('images/default-image.jpg') }}" alt="デフォルト画像">
                    @endif
                </div>

                <h1 class="text-3xl font-bold text-gray-900 mb-4">{{ $product->title }}</h1>
                <div class="mb-4">
                    <p class="text-gray-600 text-sm">
                        公開日: {{ $product->release_date }} |
                        再生時間: {{ $product->duration }}分
                    </p>
                </div>
                <div class="text-gray-700 text-lg mb-4 leading-relaxed">
                    {{-- 説明文に改行がある場合を考慮してnl2brを使用 --}}
                    <p class="whitespace-pre-line">{{ $product->description }}</p>
                </div>

                {{-- アフィリエイト購入ボタン --}}
                <div class="flex items-center space-x-4 mb-6">
                    <span class="text-2xl font-bold text-indigo-700">販売価格: ¥{{ number_format($product->price) }}</span>
                    <a href="{{ $product->affiliate_url }}" target="_blank" rel="noopener noreferrer" class="inline-flex items-center px-6 py-3 bg-indigo-600 border border-transparent rounded-md font-semibold text-white uppercase tracking-wider hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 transition ease-in-out duration-150">
                        <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z"></path></svg>
                        今すぐ購入する
                    </a>
                </div>

                {{-- 詳細情報セクション --}}
                <div class="bg-gray-50 shadow-sm rounded-lg p-6 mb-6">
                    <h3 class="text-xl font-bold text-gray-800 mb-4">作品情報</h3>
                    <div class="grid grid-cols-2 gap-4 text-sm text-gray-600">
                        @if ($product->maker)
                        <div><strong>メーカー:</strong> <a href="{{ route('categories.show', ['type' => 'makers', 'api_id' => $product->maker->api_id]) }}" class="text-indigo-600 hover:underline">{{ $product->maker->name }}</a></div>
                        @endif
                        @if ($product->label)
                        <div><strong>レーベル:</strong> <a href="{{ route('categories.show', ['type' => 'labels', 'api_id' => $product->label->api_id]) }}" class="text-indigo-600 hover:underline">{{ $product->label->name }}</a></div>
                        @endif
                        @if ($product->series)
                        <div><strong>シリーズ:</strong> <a href="{{ route('categories.show', ['type' => 'series', 'api_id' => $product->series->api_id]) }}" class="text-indigo-600 hover:underline">{{ $product->series->name }}</a></div>
                        @endif
                        @if ($product->director)
                        <div><strong>監督:</strong> <a href="{{ route('categories.show', ['type' => 'directors', 'api_id' => $product->director->api_id]) }}" class="text-indigo-600 hover:underline">{{ $product->director->name }}</a></div>
                        @endif
                        {{-- 著者の表示 --}}
                        <div class="col-span-2">
                            <strong class="text-gray-800">著者:</strong>
                            @forelse ($product->authors as $author)
                                <a href="{{ route('categories.show', ['type' => 'authors', 'api_id' => $author->api_id]) }}" class="inline-block bg-pink-100 text-pink-800 text-xs font-semibold px-2.5 py-0.5 rounded-full mr-2">{{ $author->name }}</a>
                            @empty
                                <span class="text-gray-500">情報なし</span>
                            @endforelse
                        </div>
                    </div>

                    <div class="mt-4">
                        <strong class="text-gray-800">ジャンル:</strong>
                        @forelse ($product->genres as $genre)
                            <a href="{{ route('categories.show', ['type' => 'genres', 'api_id' => $genre->api_id]) }}" class="inline-block bg-indigo-100 text-indigo-800 text-xs font-semibold px-2.5 py-0.5 rounded-full mr-2">{{ $genre->name }}</a>
                        @empty
                            <span class="text-gray-500">情報なし</span>
                        @endforelse
                    </div>

                    <div class="mt-2">
                        <strong class="text-gray-800">女優:</strong>
                        @forelse ($product->actresses as $actress)
                            <a href="{{ route('categories.show', ['type' => 'actresses', 'api_id' => $actress->api_id]) }}" class="inline-block bg-pink-100 text-pink-800 text-xs font-semibold px-2.5 py-0.5 rounded-full mr-2">{{ $actress->name }}</a>
                        @empty
                            <span class="text-gray-500">情報なし</span>
                        @endforelse
                    </div>
                </div>

                {{-- 💡 ここに人気ランキンググラフを追加 --}}
                <div class="bg-white shadow-sm rounded-lg p-6 mb-6">
                    <h3 class="text-xl font-bold text-gray-800 mb-4">人気ランキング推移 (過去30日)</h3>
                    <canvas id="rankingChart"></canvas>
                </div>

                {{-- 関連動画 --}}
                <h3 class="text-xl font-bold text-gray-800 mb-4 border-t pt-4">関連動画</h3>
                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                    {{-- 関連動画のロジックはコントローラで実装 --}}
                    @forelse($relatedProducts as $related)
                        <a href="{{ route('products.show', $related->api_product_id) }}" class="block bg-gray-50 shadow-sm hover:shadow-lg transition-shadow duration-200 rounded-lg overflow-hidden">
                            <img class="w-full h-32 object-cover"
                                 src="{{ $related->thumbnail_url }}"
                                 alt="{{ $related->title }}"
                                 onerror="this.onerror=null;this.src='{{ asset('images/default-image.jpg') }}';"
                            >
                            <div class="p-3">
                                <h4 class="text-md font-semibold text-gray-800 truncate">{{ $related->title }}</h4>
                                <p class="text-sm text-gray-600">¥{{ number_format($related->price) }}</p>
                            </div>
                        </a>
                    @empty
                        <p class="text-gray-500 col-span-3">関連動画は見つかりませんでした。</p>
                    @endforelse
                </div>
            </div>

            <div class="lg:w-1/3">
                @include('partials._sidebar')
            </div>


        </div>
    </div>
@endsection

