<div class="position-sticky pt-3">
    <ul class="nav flex-column">
        <li class="nav-item">
            <a class="nav-link active" aria-current="page" href="#">
                <span data-feather="home"></span>
                ダッシュボード
            </a>
        </li>
        {{-- アコーディオンメニューの例 --}}
        <li class="nav-item">
            <a class="nav-link" data-bs-toggle="collapse" href="#productSubmenu" role="button" aria-expanded="false" aria-controls="productSubmenu">
                <span data-feather="box"></span>
                商品管理 <i class="bi bi-chevron-down float-end"></i>
            </a>
            <div class="collapse" id="productSubmenu">
                <ul class="nav flex-column ms-3">
                    <li class="nav-item"><a class="nav-link" href="#">商品一覧</a></li>
                    <li class="nav-item"><a class="nav-link" href="#">商品追加</a></li>
                    <li class="nav-item"><a class="nav-link" href="#">カテゴリ管理</a></li>
                </ul>
            </div>
        </li>
        <li class="nav-item">
            <a class="nav-link" data-bs-toggle="collapse" href="#userSubmenu" role="button" aria-expanded="false" aria-controls="userSubmenu">
                <span data-feather="users"></span>
                ユーザー管理 <i class="bi bi-chevron-down float-end"></i>
            </a>
            <div class="collapse" id="userSubmenu">
                <ul class="nav flex-column ms-3">
                    <li class="nav-item"><a class="nav-link" href="#">ユーザー一覧</a></li>
                    <li class="nav-item"><a class="nav-link" href="#">権限設定</a></li>
                </ul>
            </div>
        </li>
        <li class="nav-item">
            <a class="nav-link" href="#">
                <span data-feather="bar-chart-2"></span>
                レポート
            </a>
        </li>
    </ul>
</div>