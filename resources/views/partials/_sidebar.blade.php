<div class="bg-white shadow-sm rounded-lg p-6">
    <h3 class="text-lg font-semibold text-gray-800 mb-4">カテゴリ</h3>
    <ul class="space-y-2">
        <li x-data="{ open: false }" class="border-b border-gray-200 pb-2">
            <button @click="open = !open" class="flex justify-between items-center w-full text-left font-medium text-gray-700 hover:text-indigo-600 focus:outline-none py-2">
                <span class="flex items-center">
                    <svg class="h-5 w-5 mr-2 text-indigo-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 4v16M17 4v16M4 8h16M4 16h16M4 4l-1 16h18l-1-16H4z"></path></svg>
                    ジャンル
                </span>
                <svg class="h-5 w-5 transform transition-transform duration-200" :class="{ 'rotate-90': open }" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path></svg>
            </button>
            <ul x-show="open" x-transition:enter="transition ease-out duration-200" x-transition:enter-start="opacity-0 scale-95" x-transition:enter-end="opacity-100 scale-100" x-transition:leave="transition ease-in duration-75" x-transition:leave-start="opacity-100 scale-100" x-transition:leave-end="opacity-0 scale-95" class="ml-4 mt-2 space-y-1 text-sm">
                @if(isset($genres) && $genres->isNotEmpty())
                    @foreach($genres as $genre)
                        <li><a href="{{ route('categories.show', ['type' => 'genres', 'api_id' => $genre->api_id]) }}" class="block text-gray-600 hover:text-indigo-500 py-1 pl-2">{{ $genre->name }} ({{ $genre->product_count }})</a></li>
                    @endforeach
                @else
                    <li>ジャンルがありません。</li>
                @endif
            </ul>
        </li>

        <li x-data="{ open: false }" class="border-b border-gray-200 pb-2">
            <button @click="open = !open" class="flex justify-between items-center w-full text-left font-medium text-gray-700 hover:text-indigo-600 focus:outline-none py-2">
                <span class="flex items-center">
                    <svg class="h-5 w-5 mr-2 text-pink-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5.121 17.804A7.47 7.47 0 0112 15c2.476 0 4.757.996 6.364 2.646m-3.535-7.778A4.5 4.5 0 1112 12a4.5 4.5 0 01-4.5-4.5z"></path></svg>
                    女優
                </span>
                <svg class="h-5 w-5 transform transition-transform duration-200" :class="{ 'rotate-90': open }" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path></svg>
            </button>
            <ul x-show="open" x-transition:enter="transition ease-out duration-200" x-transition:enter-start="opacity-0 scale-95" x-transition:enter-end="opacity-100 scale-100" x-transition:leave="transition ease-in duration-75" x-transition:leave-start="opacity-100 scale-100" x-transition:leave-end="opacity-0 scale-95" class="ml-4 mt-2 space-y-1 text-sm">
                @if(isset($actresses) && $actresses->isNotEmpty())
                    @foreach($actresses as $actress)
                        <li><a href="{{ route('categories.show', ['type' => 'actresses', 'api_id' => $actress->api_id]) }}" class="block text-gray-600 hover:text-indigo-500 py-1 pl-2">{{ $actress->name }} ({{ $actress->product_count }})</a></li>
                    @endforeach
                @else
                    <li>女優の情報がありません。</li>
                @endif
            </ul>
        </li>

        <li x-data="{ open: false }" class="border-b border-gray-200 pb-2">
            <button @click="open = !open" class="flex justify-between items-center w-full text-left font-medium text-gray-700 hover:text-indigo-600 focus:outline-none py-2">
                <span class="flex items-center">
                    <svg class="h-5 w-5 mr-2 text-teal-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path></svg>
                    著者
                </span>
                <svg class="h-5 w-5 transform transition-transform duration-200" :class="{ 'rotate-90': open }" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path></svg>
            </button>
            <ul x-show="open" x-transition:enter="transition ease-out duration-200" x-transition:enter-start="opacity-0 scale-95" x-transition:enter-end="opacity-100 scale-100" x-transition:leave="transition ease-in duration-75" x-transition:leave-start="opacity-100 scale-100" x-transition:leave-end="opacity-0 scale-95" class="ml-4 mt-2 space-y-1 text-sm">
                @if(isset($authors) && $authors->isNotEmpty())
                    @foreach($authors as $author)
                        <li><a href="{{ route('categories.show', ['type' => 'authors', 'api_id' => $author->api_id]) }}" class="block text-gray-600 hover:text-indigo-500 py-1 pl-2">{{ $author->name }} ({{ $author->product_count }})</a></li>
                    @endforeach
                @else
                    <li>著者の情報がありません。</li>
                @endif
            </ul>
        </li>

        <li x-data="{ open: false }" class="border-b border-gray-200 pb-2">
            <button @click="open = !open" class="flex justify-between items-center w-full text-left font-medium text-gray-700 hover:text-indigo-600 focus:outline-none py-2">
                <span class="flex items-center">
                    <svg class="h-5 w-5 mr-2 text-purple-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.405 9.172 5 7.5 5S4.168 5.405 3 6.253m9 0c1.168.848 2.828 1.253 4.5 1.253s3.332-.405 4.5-1.253m-18 0v13c1.168-.848 2.828-1.253 4.5-1.253s3.332.405 4.5 1.253m-18 0c1.168-.848 2.828-1.253 4.5-1.253s3.332.405 4.5 1.253m-18 0v13c1.168-.848 2.828-1.253 4.5-1.253s3.332.405 4.5 1.253m-18 0c1.168-.848 2.828-1.253 4.5-1.253s3.332.405 4.5 1.253m-18 0v13c1.168-.848 2.828-1.253 4.5-1.253s3.332.405 4.5 1.253"></path></svg>
                    監督
                </span>
                <svg class="h-5 w-5 transform transition-transform duration-200" :class="{ 'rotate-90': open }" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path></svg>
            </button>
            <ul x-show="open" x-transition:enter="transition ease-out duration-200" x-transition:enter-start="opacity-0 scale-95" x-transition:enter-end="opacity-100 scale-100" x-transition:leave="transition ease-in duration-75" x-transition:leave-start="opacity-100 scale-100" x-transition:leave-end="opacity-0 scale-95" class="ml-4 mt-2 space-y-1 text-sm">
                @if(isset($directors) && $directors->isNotEmpty())
                    @foreach($directors as $director)
                        <li><a href="{{ route('categories.show', ['type' => 'directors', 'api_id' => $director->api_id]) }}" class="block text-gray-600 hover:text-indigo-500 py-1 pl-2">{{ $director->name }} ({{ $director->product_count }})</a></li>
                    @endforeach
                @else
                    <li>監督の情報がありません。</li>
                @endif
            </ul>
        </li>

        <li x-data="{ open: false }" class="border-b border-gray-200 pb-2">
            <button @click="open = !open" class="flex justify-between items-center w-full text-left font-medium text-gray-700 hover:text-indigo-600 focus:outline-none py-2">
                <span class="flex items-center">
                    <svg class="h-5 w-5 mr-2 text-cyan-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0-6h10a2 2 0 012 2v2M7 3a2 2 0 00-2 2v2"></path></svg>
                    レーベル
                </span>
                <svg class="h-5 w-5 transform transition-transform duration-200" :class="{ 'rotate-90': open }" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path></svg>
            </button>
            <ul x-show="open" x-transition:enter="transition ease-out duration-200" x-transition:enter-start="opacity-0 scale-95" x-transition:enter-end="opacity-100 scale-100" x-transition:leave="transition ease-in duration-75" x-transition:leave-start="opacity-100 scale-100" x-transition:leave-end="opacity-0 scale-95" class="ml-4 mt-2 space-y-1 text-sm">
                @if(isset($labels) && $labels->isNotEmpty())
                    @foreach($labels as $label)
                        <li><a href="{{ route('categories.show', ['type' => 'labels', 'api_id' => $label->api_id]) }}" class="block text-gray-600 hover:text-indigo-500 py-1 pl-2">{{ $label->name }} ({{ $label->product_count }})</a></li>
                    @endforeach
                @else
                    <li>レーベルの情報がありません。</li>
                @endif
            </ul>
        </li>

        <li x-data="{ open: false }" class="border-b border-gray-200 pb-2">
            <button @click="open = !open" class="flex justify-between items-center w-full text-left font-medium text-gray-700 hover:text-indigo-600 focus:outline-none py-2">
                <span class="flex items-center">
                    <svg class="h-5 w-5 mr-2 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.5 3-9s-1.343-9-3-9m-9 9a9 9 0 019-9m-9 9c1.657 0 3-4.5 3-9s-1.343-9-3-9m9 9V7.5M7.5 12h9"></path></svg>
                    メーカー
                </span>
                <svg class="h-5 w-5 transform transition-transform duration-200" :class="{ 'rotate-90': open }" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path></svg>
            </button>
            <ul x-show="open" x-transition:enter="transition ease-out duration-200" x-transition:enter-start="opacity-0 scale-95" x-transition:enter-end="opacity-100 scale-100" x-transition:leave="transition ease-in duration-75" x-transition:leave-start="opacity-100 scale-100" x-transition:leave-end="opacity-0 scale-95" class="ml-4 mt-2 space-y-1 text-sm">
                @if(isset($makers) && $makers->isNotEmpty())
                    @foreach($makers as $maker)
                        <li><a href="{{ route('categories.show', ['type' => 'makers', 'api_id' => $maker->api_id]) }}" class="block text-gray-600 hover:text-indigo-500 py-1 pl-2">{{ $maker->name }} ({{ $maker->product_count }})</a></li>
                    @endforeach
                @else
                    <li>メーカーの情報がありません。</li>
                @endif
            </ul>
        </li>

        <li x-data="{ open: false }" class="border-b border-gray-200 pb-2">
            <button @click="open = !open" class="flex justify-between items-center w-full text-left font-medium text-gray-700 hover:text-indigo-600 focus:outline-none py-2">
                <span class="flex items-center">
                    <svg class="h-5 w-5 mr-2 text-orange-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"></path></svg>
                    シリーズ
                </span>
                <svg class="h-5 w-5 transform transition-transform duration-200" :class="{ 'rotate-90': open }" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path></svg>
            </button>
            <ul x-show="open" x-transition:enter="transition ease-out duration-200" x-transition:enter-start="opacity-0 scale-95" x-transition:enter-end="opacity-100 scale-100" x-transition:leave="transition ease-in duration-75" x-transition:leave-start="opacity-100 scale-100" x-transition:leave-end="opacity-0 scale-95" class="ml-4 mt-2 space-y-1 text-sm">
                @if(isset($series) && $series->isNotEmpty())
                    @foreach($series as $s)
                        <li><a href="{{ route('categories.show', ['type' => 'series', 'api_id' => $s->api_id]) }}" class="block text-gray-600 hover:text-indigo-500 py-1 pl-2">{{ $s->name }} ({{ $s->product_count }})</a></li>
                    @endforeach
                @else
                    <li>シリーズの情報がありません。</li>
                @endif
            </ul>
        </li>
    </ul>

    <hr class="my-4">

    <ul class="space-y-2">
        <li class="py-2">
            <a href="{{ route('products.popular') }}" class="flex items-center text-gray-700 hover:text-indigo-600 font-medium">
                <svg class="inline-block w-5 h-5 mr-2 text-yellow-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.324 1.118l1.519 4.674c.3.921-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.519-4.674a1 1 0 00-.324-1.118L2.28 9.102c-.783-.57-.381-1.81.588-1.81h4.915a1 1 0 00.95-.69l1.519-4.674z"></path></svg>
                人気動画
            </a>
        </li>
        <li class="py-2">
            <a href="{{ route('products.new') }}" class="flex items-center text-gray-700 hover:text-indigo-600 font-medium">
                <svg class="inline-block w-5 h-5 mr-2 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>
                新着動画
            </a>
        </li>
    </ul>
</div>
