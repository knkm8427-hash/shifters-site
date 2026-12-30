<!doctype html>
<html lang="ko">

<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="description" content="{{DESC}}">

    <title>{{TITLE}}</title>

    <link rel="stylesheet" href="../css/common.css">
    
    <link rel="stylesheet" href="../css/theme.css">

    <script src="../js/common.js" defer></script>
    <script src="../js/theme.js" defer></script>
</head>

<body data-theme="light" class="page-column">
    <!-- 변경: 페이지 이동 링크를 확장자 없는 서버 경로(/, /works, /about, /contact)로 통일했습니다. -->
    <a class="skip-link" href="#main-content">본문 바로가기</a>

    <header class="site-header" id="page-top">
        <div class="container site-header__inner">
            <a class="site-brand" href="/" aria-label="SHIFTERS 홈">
                SHIFTERS
            </a>

            <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-navigation" hidden>
                <span class="menu-toggle__label">메뉴 열기</span>
                <span class="menu-toggle__icon" aria-hidden="true">
                    <span></span>
                    <span></span>
                </span>
            </button>

            <nav class="site-nav" id="site-navigation" aria-label="메인 메뉴">
                <a class="site-nav__link" href="/works">WORKS</a>
                <a class="site-nav__link" href="/about" >
                    ABOUT
                </a>
                <a class="site-nav__link" href="/column" aria-current="page">COLUMN</a>
                <a class="site-nav__link" href="/contact">CONTACT</a>
            </nav>
        </div>
    </header>

    <main class="site-main column-page" id="main-content" tabindex="-1">
        <article class="column-post container">
{{COVER}}
            <header class="column-post__head">
                <p class="column-post__meta"><a href="/column">COLUMN</a> <span>{{NO}}</span> <span>{{DATE}}</span></p>
                <h1 class="column-post__title">{{H1}}</h1>
                <p class="column-post__subtitle">{{SUBTITLE}}</p>
            </header>
            <div class="column-post__body">
{{BODY}}
            </div>
            <footer class="column-post__foot">
                <p class="column-post__sign">SHIFTERS 대표 디렉터 김나경</p>
                <nav class="column-post__nav" aria-label="다른 칼럼">{{NAV}}</nav>
                <a class="arc-more column-post__cta" href="/contact">함께 이야기하기 <span aria-hidden="true">&#8599;</span></a>
            </footer>
        </article>
    </main>

    <footer class="site-footer">
        <div class="container">
            <!-- <div class="site-footer__top">
                <a class="site-brand" href="/" aria-label="SHIFTERS 홈">
                    SHIFTERS
                </a>

                <a class="site-footer__email" href="mailto:knk8427@hanmail.net">
                    hello@shift-ers.com
                    <span aria-hidden="true">↗</span>
                </a>
            </div> -->

            <!-- <div class="site-footer__bottom">
                <p>BRAND & CONTENT CREATIVE PARTNER</p>
                <p>SHIFT NEVER WORKS ALONE.</p>
            </div> -->
        </div>
    </footer>
</body>

</html>
