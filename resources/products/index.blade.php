<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>動画リスト</title>
</head>
<body>
    <h1>最新動画リスト</h1>

    @if($products->isEmpty())
        <p>動画データがありません。</p>
    @else
        <ul>
            @foreach($products as $product)
                <li>
                    <h2>{{ $product->title }}</h2>
                    <p>作品ID: {{ $product->product_id }}</p>
                    <p>公開日: {{ $product->released_on }}</p>
                    <p>価格: {{ number_format($product->price) }} 円</p>
                    {{-- サムネイル画像がある場合 --}}
                    @if($product->image_url)
                        <img src="{{ $product->image_url }}" alt="{{ $product->title }}" width="200">
                    @endif
                </li>
            @endforeach
        </ul>
    @endif
</body>
</html>
