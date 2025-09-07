<?php
// app/Observers/GenreObserver.php

namespace App\Observers;

use App\Models\Genre;
use Illuminate\Support\Str;

class GenreObserver
{
    /**
     * Handle the Genre "saving" event.
     *
     * @param  \App\Models\Genre  $genre
     * @return void
     */
    public function saving(Genre $genre)
    {
        // ジャンル名が変更された場合、またはスラッグがまだ設定されていない場合にスラッグを自動生成
        if ($genre->isDirty('name') || empty($genre->slug)) {
            $genre->slug = Str::slug($genre->name);
        }
    }

    /**
     * Handle the Genre "created" event.
     *
     * @param  \App\Models\Genre  $genre
     * @return void
     */
    public function created(Genre $genre): void
    {
        // createdイベントでは特に処理は不要
    }

    /**
     * Handle the Genre "updated" event.
     *
     * @param  \App\Models\Genre  $genre
     * @return void
     */
    public function updated(Genre $genre): void
    {
        // updatedイベントでは特に処理は不要
    }

    /**
     * Handle the Genre "deleted" event.
     *
     * @param  \App\Models\Genre  $genre
     * @return void
     */
    public function deleted(Genre $genre): void
    {
        // deletedイベントでは特に処理は不要
    }

    /**
     * Handle the Genre "restored" event.
     *
     * @param  \App\Models\Genre  $genre
     * @return void
     */
    public function restored(Genre $genre): void
    {
        // restoredイベントでは特に処理は不要
    }

    /**
     * Handle the Genre "force deleted" event.
     *
     * @param  \App\Models\Genre  $genre
     * @return void
     */
    public function forceDeleted(Genre $genre): void
    {
        // forceDeletedイベントでは特に処理は不要
    }
}
