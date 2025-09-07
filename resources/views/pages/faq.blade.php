@extends('layouts.app')

@section('title', 'よくある質問')

@section('content')
<div class="container mx-auto px-4 py-8">
    <h1 class="text-3xl font-bold text-gray-900 mb-6">よくある質問</h1>

    <div class="space-y-6">
        <div class="bg-white shadow-md rounded-lg p-6">
            <h2 class="text-xl font-semibold text-indigo-600 mb-2">Q1. サイトの利用は無料ですか？</h2>
            <p class="text-gray-700">A. はい、当サイトの閲覧やコンテンツの一部利用は無料でご利用いただけます。有料コンテンツやサービスについては、各ページに記載がありますのでご確認ください。</p>
        </div>

        <div class="bg-white shadow-md rounded-lg p-6">
            <h2 class="text-xl font-semibold text-indigo-600 mb-2">Q2. 会員登録は必要ですか？</h2>
            <p class="text-gray-700">A. コンテンツの閲覧には会員登録は不要です。コメントの投稿など、一部の機能をご利用いただくためには会員登録が必要です。</p>
        </div>

        <div class="bg-white shadow-md rounded-lg p-6">
            <h2 class="text-xl font-semibold text-indigo-600 mb-2">Q3. 推奨環境を教えてください。</h2>
            <p class="text-gray-700">A. PCおよびスマートフォンの主要なブラウザ（Google Chrome, Firefox, Safariなど）の最新バージョンを推奨しています。</p>
        </div>

        <div class="bg-white shadow-md rounded-lg p-6">
            <h2 class="text-xl font-semibold text-indigo-600 mb-2">Q4. 個人情報の取り扱いはどうなっていますか？</h2>
            <p class="text-gray-700">A. お客様の個人情報は、プライバシーポリシーに基づいて厳重に管理しています。詳細は<a href="{{ route('privacy') }}" class="text-indigo-600 hover:underline">プライバシーポリシー</a>のページをご覧ください。</p>
        </div>

        <div class="bg-white shadow-md rounded-lg p-6">
            <h2 class="text-xl font-semibold text-indigo-600 mb-2">Q5. パスワードを忘れてしまいました。</h2>
            <p class="text-gray-700">A. ログイン画面の「パスワードをお忘れの方はこちら」から、再設定手続きを行ってください。</p>
        </div>
    </div>
</div>
@endsection
