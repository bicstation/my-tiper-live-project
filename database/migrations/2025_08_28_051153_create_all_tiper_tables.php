<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Run the migrations.
     */
    public function up(): void
    {
        // raw_api_data テーブル
        Schema::create('raw_api_data', function (Blueprint $table) {
            $table->id();
            $table->string('api_source', 50)->index();
            $table->string('api_product_id', 255)->unique();
            $table->string('api_service', 50)->nullable();
            $table->string('api_floor', 50)->nullable();
            $table->longText('raw_json_data')->nullable();
            $table->boolean('migrated')->default(false);
            $table->timestamps();
        });

        // products テーブル
        Schema::create('products', function (Blueprint $table) {
            $table->id();
            $table->string('api_source', 50)->index();
            $table->string('api_product_id', 255);
            $table->string('title', 255);
            $table->text('description')->nullable();
            $table->string('url', 255)->nullable();
            $table->string('sample_movie_url', 512)->nullable();
            $table->string('main_image_url', 512)->nullable();
            $table->string('thumbnail_url', 512)->nullable();
            $table->date('release_date')->nullable();
            $table->integer('price')->nullable();
            $table->integer('volume')->nullable();
            $table->bigInteger('maker_id')->unsigned()->nullable();
            $table->bigInteger('label_id')->unsigned()->nullable();
            $table->bigInteger('series_id')->unsigned()->nullable();
            $table->bigInteger('director_id')->unsigned()->nullable();
            $table->timestamps();
            $table->unique(['api_source', 'api_product_id']);
        });

        // makers, labels, series, directors, genres, actresses, authors テーブル
        $tables = ['makers', 'labels', 'series', 'directors', 'genres', 'actresses', 'authors'];
        foreach ($tables as $table) {
            Schema::create($table, function (Blueprint $blueprint) {
                $blueprint->id();
                $blueprint->string('api_source', 50)->nullable();
                $blueprint->string('api_id', 255)->nullable();
                $blueprint->string('name', 255)->unique();
                $blueprint->integer('product_count')->default(0);
                $blueprint->timestamps();
            });
        }

        // actressesテーブルにルビ用のカラムを追加
        Schema::table('actresses', function (Blueprint $table) {
            $table->string('ruby', 255)->nullable()->after('name');
        });

        // 中間テーブル
        Schema::create('product_genre', function (Blueprint $table) {
            $table->unsignedBigInteger('product_id');
            $table->unsignedBigInteger('genre_id');
            $table->primary(['product_id', 'genre_id']);
            $table->timestamps();
        });

        Schema::create('product_actress', function (Blueprint $table) {
            $table->unsignedBigInteger('product_id');
            $table->unsignedBigInteger('actress_id');
            $table->primary(['product_id', 'actress_id']);
            $table->timestamps();
        });

        Schema::create('product_author', function (Blueprint $table) {
            $table->unsignedBigInteger('product_id');
            $table->unsignedBigInteger('author_id');
            $table->primary(['product_id', 'author_id']);
            $table->timestamps();
        });
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::dropIfExists('raw_api_data');
        Schema::dropIfExists('products');
        Schema::dropIfExists('product_genre');
        Schema::dropIfExists('product_actress');
        Schema::dropIfExists('product_author');

        $tables = ['makers', 'labels', 'series', 'directors', 'genres', 'actresses', 'authors'];
        foreach ($tables as $table) {
            Schema::dropIfExists($table);
        }
    }
};
