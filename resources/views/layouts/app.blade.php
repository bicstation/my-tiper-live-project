<!DOCTYPE html>
<html lang="{{ str_replace('_', '-', app()->getLocale()) }}">

<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="csrf-token" content="{{ csrf_token() }}">

    {{-- SEO & SNS Friendly Meta Tags --}}
    <title>@yield('title', config('app.name', 'サイト名'))</title>
    <meta name="description" content="@yield('description', config('app.description', 'サイトのディスクリプション'))">
    <link rel="canonical" href="@yield('canonical', url()->current())">

    {{-- Open Graph / Facebook --}}
    <meta property="og:type" content="@yield('og_type', 'website')">
    <meta property="og:title" content="@yield('og_title', config('app.name', 'サイト名'))">
    <meta property="og:description" content="@yield('og_description', config('app.description', 'サイトのディスクリプション'))">
    <meta property="og:url" content="@yield('og_url', url()->current())">
    <meta property="og:image" content="@yield('og_image', asset('images/ogp.jpg'))">

    {{-- Twitter --}}
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="@yield('twitter_title', config('app.name', 'サイト名'))">
    <meta name="twitter:description" content="@yield('twitter_description', config('app.description', 'サイトのディスクリプション'))">
    <meta name="twitter:image" content="@yield('twitter_image', asset('images/ogp.jpg'))">

    {{-- Fonts --}}
    <link rel="preconnect" href="https://fonts.bunny.net">
    <link href="https://fonts.bunny.net/css?family=figtree:400,500,600&display=swap" rel="stylesheet" />

    {{-- CSS and JS --}}
    @vite(['resources/css/app.css', 'resources/js/app.js'])
</head>

<body class="font-sans antialiased bg-gray-100">
    <div class="min-h-screen flex flex-col">
        {{-- トップナビゲーション --}}
        @include('partials._header_nav')

        {{-- メインコンテンツエリア --}}
        <div class="flex flex-1 container mx-auto px-4 sm:px-6 lg:px-8 py-6">
            {{-- サイドバー --}}
            <aside class="w-64 mr-8 hidden lg:block">
                @include('partials._sidebar')
            </aside>

            {{-- メインコンテンツ --}}
            <main class="flex-1">
                {{-- ヘッダー（パンくずリストなど） --}}
                @isset($header)
                    <header class="bg-white shadow-sm rounded-lg p-4 mb-6">
                        {{ $header }}
                    </header>
                @endisset

                {{-- ページごとのコンテンツ --}}
                @yield('content')
            </main>
        </div>

        {{-- フッター --}}
        @include('partials._footer')
    </div>

    @stack('scripts')
</body>

</html>
