<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class ProductRanking extends Model
{
    use HasFactory;

    /**
     * このモデルに関連付けられているテーブル
     *
     * @var string
     */
    protected $table = 'product_rankings';

    /**
     * 複数代入可能な属性
     *
     * @var array<int, string>
     */
    protected $fillable = [
        'product_id',
        'ranking',
        'date',
    ];

    /**
     * 日付として扱う属性
     *
     * @var array
     */
    protected $casts = [
        'date' => 'date',
    ];

    /**
     * 商品を取得するためのリレーション
     */
    public function product()
    {
        return $this->belongsTo(Product::class, 'product_id', 'api_product_id');
    }
}
