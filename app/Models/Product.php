<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class Product extends Model
{
    use HasFactory;

    // このモデルがproductsテーブルを使用することを指定
    protected $table = 'products';

    // 一括割り当て可能なカラムを定義
    protected $fillable = [
        'api_source',
        'api_product_id',
        'title',
        'item_url',
        'image_url',
        'original_title',
        'description',
        'url',
        'affiliate_url',
        'sample_movie_url',
        'status',
        'release_date',
        'dvd_id',
        'product_code',
        'price',
        'raw_json_data',
        'volume',
        'main_image_url',
        'image_path',
        'category',
        'maker_id',
        'series_id',
        'director_id',
        'raw_maker_name',
        'label_id',
        'thumbnail_url',
        'migrated',
        'duration', // durationを追加
    ];

    // 日付として扱うカラム
    protected $dates = [
        'release_date',
    ];

    /**
     * メーカーとのリレーション
     */
    public function maker()
    {
        return $this->belongsTo(Maker::class);
    }

    /**
     * シリーズとのリレーション
     */
    public function series()
    {
        return $this->belongsTo(Series::class);
    }

    /**
     * 監督とのリレーション
     */
    public function director()
    {
        return $this->belongsTo(Director::class);
    }

    /**
     * レーベルとのリレーション
     */
    public function label()
    {
        return $this->belongsTo(Label::class);
    }

    /**
     * 女優との多対多リレーション
     */
    public function actresses()
    {
        return $this->belongsToMany(Actress::class, 'product_actress');
    }

    /**
     * ジャンルとの多対多リレーション
     */
    public function genres()
    {
        return $this->belongsToMany(Genre::class, 'product_genre');
    }

    /**
     * 著者との多対多リレーション
     */
    public function authors()
    {
        return $this->belongsToMany(Author::class, 'product_author');
    }

    /**
     * monoとの多対多リレーション
     */
    public function monos()
    {
        return $this->belongsToMany(Mono::class, 'product_mono');
    }
}
