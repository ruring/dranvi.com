# -*- coding: utf-8 -*-
"""뉴스 게시판 생성기. news.json을 읽어 index.html(목록)과 자체 뉴스 글 페이지를 만든다.

항목 형식 (news.json, 최신 글이 위):
  date   "2026-12-19"
  title  카드에 나오는 내용 한 줄 (우리 말로 쓴 것)
  sub    (선택) 작은 둘째 줄
  photo  img/ 안의 사진 파일 이름 (640x400)
  source 오른쪽 아래에 나오는 뉴스사 이름. 자체 뉴스는 "드란비"
  url    기사 주소. 누르면 새 탭으로 열림
  shot   (url이 없을 때) img/ 안의 기사 스크린샷 파일 이름. 누르면 그림이 열림
  id + body  (자체 뉴스) id는 영문 파일 이름, body는 문단 목록. <id>.html 글 페이지가 만들어짐
  post_photo (선택, 자체 뉴스) 글 페이지에 쓰는 큰 사진 (1200x800). 없으면 photo를 씀
  links      (선택, 자체 뉴스) 글 아래 관련 링크 목록 [{"label": "...", "url": "..."}]

실행: python news/build.py
"""
import io, json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape

HEAD = """<!DOCTYPE html>
<html lang="ko">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} | 주식회사 드란비</title>
    <meta name="description" content="{desc}">
    <meta property="og:title" content="{title} | 주식회사 드란비">
    <meta property="og:description" content="{desc}">
    <meta property="og:url" content="https://dranvi.com/news/{path}">
    <meta property="og:type" content="website">
    <link rel="canonical" href="https://dranvi.com/news/{path}">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="../styles.css?v=20261219e">
    <link rel="stylesheet" href="news.css?v=20261219b">
</head>

<body>
    <div class="background-glow"></div>

    <nav aria-label="주요 메뉴">
        <a class="logo" href="../" aria-label="드란비 홈페이지로 이동">
            <img src="../logo.svg" alt="Dranvi 드란비" class="logo-img" onerror="if(!this.dataset.fallback){{this.dataset.fallback='png'; this.src='../logo.png';}}else{{this.style.display='none'; this.nextElementSibling.style.display='block';}}">
            <span class="logo-text" style="display:none;">Dranvi 드란비</span>
        </a>
        <a class="lang-btn home-link" href="{back}">{backlabel}</a>
    </nav>
"""

FOOT = """
        <footer class="news-footer">
            <a href="mailto:contact@dranvi.com">contact@dranvi.com</a>
            <p>&copy; 2026 Dranvi Co., Ltd. All rights reserved.</p>
        </footer>
    </main>
</body>

</html>
"""


def fmt_date(d):
    return d.replace('-', '.')


def card(it):
    own = bool(it.get('body'))
    if own:
        href, attrs = it['id'] + '.html', ''
    elif it.get('url'):
        href, attrs = it['url'], ' target="_blank" rel="noopener"'
    else:
        href, attrs = 'img/' + it['shot'], ' target="_blank" rel="noopener"'
    sub = '\n                        <p class="news-sub">%s</p>' % E(it['sub']) if it.get('sub') else ''
    return """                <a class="news-card%s" href="%s"%s>
                    <div class="news-photo"><img src="img/%s" alt="" width="640" height="400" loading="lazy"></div>
                    <div class="news-body">
                        <time datetime="%s">%s</time>
                        <h2>%s</h2>%s
                        <p class="news-source">%s</p>
                    </div>
                </a>""" % (' own' if own else '', E(href, quote=True), attrs, E(it['photo'], quote=True),
                           it['date'], fmt_date(it['date']), E(it['title']), sub, E(it['source']))


def links_html(it):
    if not it.get('links'):
        return ''
    rows = '\n'.join('                <li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (E(l['url'], quote=True), E(l['label']))
                     for l in it['links'])
    return '\n            <h2 class="news-post-links-title">관련 링크</h2>\n            <ul class="news-post-links">\n%s\n            </ul>' % rows


def main():
    items = json.load(io.open(os.path.join(HERE, 'news.json'), encoding='utf-8'))
    items = sorted(items, key=lambda x: x['date'], reverse=True)  # 같은 날짜는 적힌 순서 유지
    page = HEAD.format(title='뉴스', desc='주식회사 드란비(Dranvi Co., Ltd.)의 언론 보도와 회사 소식을 모아 둔 게시판입니다.',
                       path='', back='../', backlabel='홈으로')
    page += """
    <main class="news-main">
        <header class="news-hero">
            <p class="eyebrow">News</p>
            <h1>뉴스</h1>
            <p class="news-intro">드란비를 다룬 언론 보도와 회사 소식입니다. 카드를 누르면 해당 기사로 이동합니다.</p>
        </header>

        <section class="news-section" aria-label="뉴스 목록">
            <div class="section-heading">
                <span class="status-badge">전체 %d건</span>
            </div>
            <div class="news-grid">
%s
            </div>
        </section>
""" % (len(items), '\n'.join(card(it) for it in items)) + FOOT
    io.open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page)

    for it in items:
        if not it.get('body'):
            continue
        p = HEAD.format(title=E(it['title']), desc=E(it['body'][0][:120]), path=it['id'] + '.html',
                        back='./', backlabel='목록으로')
        p += """
    <main class="news-main">
        <article class="news-post">
            <p class="eyebrow">Dranvi News</p>
            <h1>%s</h1>
            <p class="news-post-meta"><time datetime="%s">%s</time> · %s</p>
            <img class="news-post-photo" src="img/%s" alt="" width="%d" height="%d">
%s%s
        </article>
""" % (E(it['title']), it['date'], fmt_date(it['date']), E(it['source']),
       E(it.get('post_photo') or it['photo'], quote=True), 1200 if it.get('post_photo') else 640, 800 if it.get('post_photo') else 400,
       '\n'.join('            <p>%s</p>' % E(x) for x in it['body']), links_html(it)) + FOOT
        io.open(os.path.join(HERE, it['id'] + '.html'), 'w', encoding='utf-8', newline='\n').write(p)
    print('built', len(items), 'items')


if __name__ == '__main__':
    main()
