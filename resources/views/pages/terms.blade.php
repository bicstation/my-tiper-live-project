@extends('layouts.app')

@section('title', '利用規約')

@section('content')
<div class="container mx-auto px-4 py-8 max-w-4xl">
    <h1 class="text-3xl font-bold text-gray-900 mb-6 text-center">利用規約</h1>

    <div class="bg-white shadow-md rounded-lg p-8">
        <p class="text-sm text-gray-500 mb-6 text-center">最終改定日: 2024年7月1日</p>

        <section class="mb-8">
            <h2 class="text-2xl font-semibold text-indigo-600 mb-4">第1条 本規約の適用範囲</h2>
            <p class="text-gray-700 leading-relaxed">
                本規約は、当サイト（以下「本サービス」といいます）の利用に関する一切の事項に適用されるものとします。本サービスを利用されるお客様は、本規約に同意したものとみなされます。
            </p>
        </section>

        <section class="mb-8">
            <h2 class="text-2xl font-semibold text-indigo-600 mb-4">第2条 サービスの利用</h2>
            <p class="text-gray-700 leading-relaxed mb-4">
                1. お客様は、自己の責任において本サービスを利用するものとします。
            </p>
            <p class="text-gray-700 leading-relaxed">
                2. 本サービスには、コンテンツの閲覧の他に、コメント投稿などの機能が含まれます。これらの機能を利用する場合、別途定められたルールやガイドラインを遵守するものとします。
            </p>
        </section>

        <section class="mb-8">
            <h2 class="text-2xl font-semibold text-indigo-600 mb-4">第3条 禁止事項</h2>
            <div class="text-gray-700 leading-relaxed">
                本サービスの利用にあたり、以下の行為を禁止します。
                <ul class="list-disc list-inside mt-2 space-y-2">
                    <li>法令または公序良俗に違反する行為</li>
                    <li>他の利用者または第三者の権利（著作権、プライバシー権など）を侵害する行為</li>
                    <li>本サービスの運営を妨害する行為</li>
                    <li>虚偽の情報を登録する行為</li>
                </ul>
            </div>
        </section>

        <section class="mb-8">
            <h2 class="text-2xl font-semibold text-indigo-600 mb-4">第4条 知的財産権</h2>
            <p class="text-gray-700 leading-relaxed">
                本サービス上のコンテンツ（動画、画像、文章など）に関する著作権、商標権、その他の知的財産権は、当社または正当な権利を有する第三者に帰属します。これらのコンテンツを無断で複製、転載、公衆送信等することは、法律により禁止されています。
            </p>
        </section>

        <section class="mb-8">
            <h2 class="text-2xl font-semibold text-indigo-600 mb-4">第5条 サービスの変更・停止</h2>
            <p class="text-gray-700 leading-relaxed">
                当社は、事前の通知なく、本サービスの内容を変更、追加、または停止できるものとします。
            </p>
        </section>

        <section>
            <h2 class="text-2xl font-semibold text-indigo-600 mb-4">第6条 免責事項</h2>
            <p class="text-gray-700 leading-relaxed mb-4">
                1. 当社は、本サービスに掲載された情報に関して、その完全性、正確性、有用性について、いかなる保証も行いません。
            </p>
            <p class="text-gray-700 leading-relaxed">
                2. 本サービスの利用により生じた損害について、当社は一切の責任を負わないものとします。
            </p>
        </section>
    </div>
</div>
@endsection
