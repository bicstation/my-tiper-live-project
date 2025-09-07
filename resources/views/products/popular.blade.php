<?php
// /resources/views/products/popular.blade.php
?>
@extends('layouts.app')

@section('title', '人気動画一覧')

@section('content')
<div class="container mx-auto px-4 py-8">
    <div class="mb-8">
        <h2 class="text-2xl font-bold text-gray-900 mb-4">人気動画一覧</h2>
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

                        <a href="{{ route('products.show', ['api_product_id' => $product->api_product_id]) }}">
                            {{-- 商品画像 --}}
                            <div class="w-full h-40 overflow-hidden relative">
                                <img src="{{ $product->thumbnail_url }}" alt="{{ $product->title }}"
                                    class="w-full h-full object-cover">
                                {{-- 発売日 --}}
                                <div
                                    class="absolute bottom-2 left-2 bg-black bg-opacity-50 text-white text-xs font-bold px-2 py-1 rounded-full">
                                    {{ \Carbon\Carbon::parse($product->release_date)->format('Y.m.d') }}
                                </div>
                            </div>
                            <div class="p-3">
                                {{-- タイトル --}}
                                <h3 class="text-sm font-semibold text-gray-800 mb-1 leading-tight line-clamp-2">
                                    {{ $product->title }}
                                </h3>

                                {{-- 女優 --}}
                                @if ($product->actresses->isNotEmpty())
                                    <p class="text-xs text-gray-600">
                                        @foreach ($product->actresses as $actress)
                                            <a href="{{ route('categories.show', ['type' => 'actresses', 'api_id' => $actress->api_id]) }}"
                                                class="hover:underline">{{ $actress->name }}</a>@if (!$loop->last)、@endif
                                        @endforeach
                                    </p>
                                @endif
                                {{-- メーカー --}}
                                @if ($product->maker)
                                    <p class="text-xs text-gray-500 mt-1">{{ $product->maker->name }}</p>
                                @endif
                            </div>
                        </a>
                    </div>
                @endforeach
            @else
                <p class="text-gray-600 text-center col-span-full">現在、人気の動画はありません。</p>
            @endif
        </div>
    </div>

    {{-- ページネーションリンク --}}
    @if (isset($products) && $products->hasPages())
        <div class="mt-8">
            {{ $products->links() }}
        </div>
    @endif
</div>
@endsection
