@extends('layouts.app')

@section('title', 'プライバシーポリシー')

@section('content')
<div class="container mx-auto px-4 py-8 max-w-4xl">
    <h1 class="text-3xl font-bold text-gray-900 mb-6 text-center">プライバシーポリシー</h1>

    <div class="bg-white shadow-md rounded-lg p-8">
        <p class="text-sm text-gray-500 mb-6 text-center">最終改定日: 2024年7月1日</p>

        <section class="mb-8">
            <h2 class="text-2xl font-semibold text-indigo-600 mb-4">第1条 個人情報の取得</h2>
            <p class="text-gray-700 leading-relaxed">
                本サービスは、お客様がコメントを投稿する際やお問い合わせを行う際などに、氏名、メールアドレスなどの個人情報を取得することがあります。
            </p>
        </section>

        <section class="mb-8">
            <h2 class="text-2xl font-semibold text-indigo-600 mb-4">第2条 個人情報の利用目的</h2>
            <p class="text-gray-700 leading-relaxed">
                取得した個人情報は、以下の目的のためにのみ利用します。
                <ul class="list-disc list-inside mt-2 space-y-2">
                    <li>本サービスの運営、維持、改善のため</li>
                    <li>お客様からのお問い合わせに対応するため</li>
                    <li>重要な通知をお知らせするため</li>
                </ul>
            </p>
        </section>

        <section class="mb-8">
            <h2 class="text-2xl font-semibold text-indigo-600 mb-4">第3条 個人情報の第三者提供</h2>
            <p class="text-gray-700 leading-relaxed">
                お客様の同意を得ることなく、個人情報を第三者に提供することはありません。ただし、法令に基づく場合など正当な理由がある場合はこの限りではありません。
            </p>
        </section>

        <section class="mb-8">
            <h2 class="text-2xl font-semibold text-indigo-600 mb-4">第4条 個人情報の管理</h2>
            <p class="text-gray-700 leading-relaxed">
                取得した個人情報は厳重に管理し、不正アクセス、紛失、破壊、改ざん、漏洩などから保護するための適切な措置を講じます。
            </p>
        </section>

        <section class="mb-8">
            <h2 class="text-2xl font-semibold text-indigo-600 mb-4">第5条 クッキー（Cookie）について</h2>
            <p class="text-gray-700 leading-relaxed">
                本サービスでは、利用状況の分析や利便性の向上のため、クッキーを使用することがあります。クッキーには個人を特定できる情報は含まれておらず、お客様のプライバシーを侵害することはありません。
            </p>
        </section>

        <section>
            <h2 class="text-2xl font-semibold text-indigo-600 mb-4">第6条 本ポリシーの変更</h2>
            <p class="text-gray-700 leading-relaxed">
                本ポリシーの内容は、必要に応じて変更することがあります。変更後のポリシーは、当サイトに掲載された時点で効力を生じるものとします。
            </p>
        </section>
    </div>
</div>
@endsection
