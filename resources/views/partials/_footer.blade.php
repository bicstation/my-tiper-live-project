<footer class="bg-gray-800 text-gray-300 py-10 mt-12">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 md:grid-cols-3 gap-8">
        {{-- 列1: 会社情報/サイト概要 --}}
        <div>
            <h4 class="text-lg font-semibold text-white mb-4">TiperLive</h4>
            <p class="text-sm leading-relaxed mb-4">
                TiperLiveは、厳選された動画コンテンツを紹介・販売するアフィリエイトサイトです。
                あなたの「見たい」をきっと見つけられます。
            </p>
            <div class="flex space-x-4">
                <a href="#" class="text-gray-400 hover:text-white transition duration-200" aria-label="Twitter">
                    <svg class="w-6 h-6" fill="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                        <path
                            d="M8.29 20.251c7.547 0 11.675-6.253 11.675-11.675 0-.178 0-.356-.012-.534A8.348 8.348 0 0022 5.92a8.19 8.19 0 01-2.357.646 4.118 4.118 0 001.804-2.27 8.222 8.222 0 01-2.605.996 4.107 4.107 0 00-6.993 3.743 11.65 11.65 0 01-8.457-4.287 4.107 4.107 0 001.27 5.477A4.072 4.072 0 012 10.77v.058a4.105 4.105 0 003.292 4.022 4.095 4.095 0 01-1.853.07 4.108 4.108 0 003.834 2.85A8.233 8.233 0 012 18.407a11.616 11.616 0 006.29 1.844c7.547 0 11.675-6.253 11.675-11.675 0-.178 0-.356-.012-.534A8.348 8.348 0 0022 5.92a8.19 8.19 0 01-2.357.646 4.118 4.118 0 001.804-2.27 8.222 8.222 0 01-2.605.996 4.107 4.107 0 00-6.993 3.743 11.65 11.65 0 01-8.457-4.287 4.107 4.107 0 001.27 5.477A4.072 4.072 0 012 10.77v.058a4.105 4.105 0 003.292 4.022 4.095 4.095 0 01-1.853.07 4.108 4.108 0 003.834 2.85A8.233 8.233 0 012 18.407a11.616 11.616 0 006.29 1.844z">
                        </path>
                    </svg>
                </a>
                <a href="#" class="text-gray-400 hover:text-white transition duration-200" aria-label="GitHub">
                    <svg class="w-6 h-6" fill="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                        <path fill-rule="evenodd"
                            d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.47.087.567-.207.567-.466 0-.228-.008-.883-.013-1.745-2.782.607-3.369-1.34-3.369-1.34-.455-1.15-.111-1.464-.081-1.554.249-.17.63-.131.96.09.29.22.61.542.92.747.806 1.378 2.152.98 2.67.748.087-.58.337-.98.614-1.207-2.096-.237-4.305-1.055-4.305-4.68 0-1.03.368-1.876 1.024-2.535-.103-.238-.446-1.274.097-2.657 0 0 .837-.253 2.747 1.028A9.593 9.593 0 0112 6.844c.85.004 1.7.112 2.5.326 1.91-1.281 2.747-1.028 2.747-1.028.543 1.383.2 2.419.097 2.657.656.66 1.024 1.505 1.024 2.535 0 3.633-2.21 4.439-4.312 4.673.344.298.653.882.653 1.777 0 1.285-.012 2.321-.012 2.648 0 .262.095.556.573.465C20.134 20.197 23 16.442 23 12.017 23 6.484 18.522 2 13 2h-1z"
                            clip-rule="evenodd" />
                    </svg>
                </a>
                {{-- 他のSNSアイコンも追加可能 --}}
            </div>
        </div>

        {{-- 列2: サイトマップ --}}
        <div>
            <h4 class="text-lg font-semibold text-white mb-4">サイトマップ</h4>
            <ul class="space-y-2 text-sm">
                <li><a href="{{ route('home') }}" class="hover:text-white transition duration-200">ホーム</a></li>
                <li><a href="{{ route('products.index') }}" class="hover:text-white transition duration-200">動画一覧</a>
                </li>
                <li><a href="#" class="hover:text-white transition duration-200">カテゴリ</a></li>
                <li><a href="{{ route('products.popular') }}" class="hover:text-white transition duration-200">人気動画</a></li>
                <li><a href="{{ route('products.new') }}" class="hover:text-white transition duration-200">新着動画</a></li>
                <li><a href="https://blog.tiper.live/" class="hover:text-white transition duration-200">ブログ</a></li>
            </ul>
        </div>

        {{-- 列3: ヘルプとサポート --}}
        <div>
            <h4 class="text-lg font-semibold text-white mb-4">ヘルプ & サポート</h4>
            <ul class="space-y-2 text-sm">
                <li><a href="{{ route('faq') }}" class="hover:text-white transition duration-200">よくある質問</a></li>
                <li><a href="{{ route('contact') }}" class="hover:text-white transition duration-200">お問い合わせ</a></li>
                <li><a href="{{ route('terms') }}" class="hover:text-white transition duration-200">利用規約</a></li>
                <li><a href="{{ route('privacy') }}" class="hover:text-white transition duration-200">プライバシーポリシー</a></li>
            </ul>
        </div>
    </div>
    <div
        class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-8 text-center text-sm text-gray-400 border-t border-gray-700 pt-6">
        © {{ date('Y') }} TiperLive. All rights reserved.
    </div>
</footer>
