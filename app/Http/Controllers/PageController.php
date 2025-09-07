<?php
// App\Http\Controllers\PageController.php

namespace App\Http\Controllers;

use Illuminate\Http\Request;

class PageController extends BaseController
{
    public function faq()
    {

        $sidebarData = $this->getSidebarData();

        return view('pages.faq', $sidebarData);
    }

    public function contact()
    {
        return view('pages.contact');
    }

    public function terms()
    {
      $sidebarData = $this->getSidebarData();

        return view('pages.terms', $sidebarData);
    }

    public function privacy()
    {
                $sidebarData = $this->getSidebarData();

        return view('pages.privacy', $sidebarData);
    }
}
