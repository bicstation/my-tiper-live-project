<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class Genre extends Model
{
    use HasFactory;

    /**
     * 複数代入可能な属性
     *
     * @var array<int, string>
     */
    protected $fillable = [
        'name',
        'api_id',
        'product_count',
    ];

    /**
     * ジャンルに紐づく動画を取得する（多対多のリレーション）
     */
    public function products()
    {
        return $this->belongsToMany(Product::class, 'product_genre', 'genre_id', 'product_id');
    }
}
