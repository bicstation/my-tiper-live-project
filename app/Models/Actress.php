<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class Actress extends Model
{
    use HasFactory;

    /**
     * マスアサインメント可能な属性
     *
     * @var array<int, string>
     */
    protected $fillable = [
        'actress_name',
    ];

    /**
     * 関連するproductsを取得する
     */
    public function products()
    {
        return $this->belongsToMany(Product::class, 'product_actress');
    }
}
