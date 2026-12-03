r"""
WuwaGoods 사용 가이드 사이트를 만든다(외부 패키지 없이 python 만으로).

  python build.py

입력
  guide/{ko,en,ja,zh}.md   가이드 원문(아래의 작은 마크다운 문법만 쓴다)
  changelog.json           앱 저장소의 scripts/export_changelog.py 가 내보낸 버전별 변경점
  img/{lang}/*.webp        언어별 스크린샷. 가이드에서 ![설명](이름) 으로 쓴다(확장자·폴더 없이)

출력(커밋해서 Vercel 이 그대로 배포한다)
  index.html               ?lang= → 전에 고른 언어 → 브라우저 언어 순으로 /{lang}/ 로 보낸다
  {lang}/index.html        가이드
  {lang}/changelog.html    변경점
  CHANGELOG.md             깃허브에서 보는 변경점(한국어·영어)
  style.css

마크다운: # ## ### 제목, 빈 줄로 나눈 문단, - 목록, 1. 목록, > 인용, **굵게**, `코드`, [글](주소),
이미지만 있는 줄은 스크린샷 묶음으로 나란히 놓는다. 맨 위 --- 사이에 title·description.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
LANGS = ['ko', 'en', 'ja', 'zh']
HTML_LANG = {'ko': 'ko', 'en': 'en', 'ja': 'ja', 'zh': 'zh-Hans'}
LANG_NAME = {'ko': '한국어', 'en': 'English', 'ja': '日本語', 'zh': '简体中文'}
UI = {
    'ko': {'guide': '사용 가이드', 'changelog': '변경점', 'toc': '이 페이지', 'changelog_title': 'WuwaGoods 변경점',
           'changelog_desc': '버전별로 바뀐 점이에요.', 'top': '맨 위로',
           'footer': '팬이 만든 비영리 비공식 앱이에요. 게임 이름·캐릭터·이미지 등 게임 관련 권리는 Kuro Games에 있어요.'},
    'en': {'guide': 'User guide', 'changelog': 'Changelog', 'toc': 'On this page', 'changelog_title': 'WuwaGoods Changelog',
           'changelog_desc': 'What changed in each version.', 'top': 'Back to top',
           'footer': 'An unofficial, non-commercial fan-made app. All game-related rights, including the game name, characters and images, belong to Kuro Games.'},
    'ja': {'guide': '使い方ガイド', 'changelog': '変更点', 'toc': 'このページ', 'changelog_title': 'WuwaGoods 変更点',
           'changelog_desc': 'バージョンごとの変更点です。', 'top': 'トップへ',
           'footer': 'ファンが作った非営利の非公式アプリです。ゲーム名・キャラ・画像などゲーム関連の権利はKuro Gamesに帰属します。'},
    'zh': {'guide': '使用指南', 'changelog': '更新日志', 'toc': '本页内容', 'changelog_title': 'WuwaGoods 更新日志',
           'changelog_desc': '各版本的变更内容。', 'top': '回到顶部',
           'footer': '粉丝制作的非营利非官方应用。游戏名称、角色、图片等游戏相关权利归 Kuro Games 所有。'},
}

# Vercel Web Analytics(대시보드에서 켜야 모인다). 개인 정보·쿠키 없이 방문 수만 센다.
ANALYTICS = ('<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments);};</script>\n'
             '<script defer src="/_vercel/insights/script.js"></script>')


CUR_LANG = ' aria-current="true"'
CUR_PAGE = ' aria-current="page"'


def slug(text):
    t = re.sub(r'<[^>]+>', '', text).strip().lower()
    t = re.sub(r'[^\w\s-]', '', t)
    return re.sub(r'\s', '-', t)


def inline(text):
    t = html.escape(text, quote=False)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', t)
    return t


IMG = re.compile(r'!\[([^\]]*)\]\(([^)\s]+)\)')


def shots(line, lang):
    figs = []
    for alt, name in IMG.findall(line):
        src = f'../img/{lang}/{name}.webp'
        if not os.path.exists(os.path.join(ROOT, 'img', lang, name + '.webp')):
            sys.exit(f'{lang}: 그림 없음 {name}')
        a = html.escape(alt)
        figs.append(f'<figure><a href="{src}"><img src="{src}" alt="{a}" width="540" height="1080" loading="lazy"></a>'
                    f'<figcaption>{a}</figcaption></figure>')
    return '<div class="shots">' + ''.join(figs) + '</div>'


def markdown(text, lang):
    meta = {}
    if text.startswith('---'):
        head, text = text[3:].split('\n---', 1)
        for line in head.strip().splitlines():
            k, v = line.split(':', 1)
            meta[k.strip()] = v.strip()
    out, toc, para, lst = [], [], [], None

    def flush():
        nonlocal para, lst
        if para:
            out.append('<p>' + inline(' '.join(para)) + '</p>')
            para = []
        if lst:
            out.append(f'</{lst}>')
            lst = None

    for raw in text.strip('\n').split('\n'):
        line = raw.rstrip()
        if not line:
            flush()
            continue
        m = re.match(r'(#{1,3}) (.+)', line)
        if m:
            flush()
            n, title = len(m.group(1)), m.group(2)
            if n == 1:
                out.append(f'<h1>{inline(title)}</h1>')
            else:
                sid = slug(title)
                out.append(f'<h{n} id="{sid}"><a class="anchor" href="#{sid}">{inline(title)}</a></h{n}>')
                if n == 2:
                    toc.append((sid, title))
            continue
        if IMG.match(line) and not IMG.sub('', line).strip():
            flush()
            out.append(shots(line, lang))
            continue
        if line.startswith('> '):
            flush()
            out.append('<blockquote>' + inline(line[2:]) + '</blockquote>')
            continue
        m = re.match(r'(-|\d+\.) (.+)', line)
        if m:
            kind = 'ul' if m.group(1) == '-' else 'ol'
            if para:
                out.append('<p>' + inline(' '.join(para)) + '</p>')
                para = []
            if lst != kind:
                if lst:
                    out.append(f'</{lst}>')
                out.append(f'<{kind}>')
                lst = kind
            out.append('<li>' + inline(m.group(2)) + '</li>')
            continue
        if lst:
            out.append(f'</{lst}>')
            lst = None
        para.append(line)
    flush()
    return meta, '\n'.join(out), toc


def page(lang, title, description, body, active, toc=None):
    ui = UI[lang]
    other = ''.join(
        f'<a href="../{l}/{"" if active == "guide" else "changelog.html"}" hreflang="{HTML_LANG[l]}" lang="{HTML_LANG[l]}"'
        f'{CUR_LANG if l == lang else ""} data-lang="{l}">{LANG_NAME[l]}</a>' for l in LANGS)
    nav = (f'<a href="./"{CUR_PAGE if active == "guide" else ""}>{ui["guide"]}</a>'
           f'<a href="changelog.html"{CUR_PAGE if active == "changelog" else ""}>{ui["changelog"]}</a>')
    side = ''
    if toc:
        side = (f'<nav class="toc" aria-label="{ui["toc"]}"><p>{ui["toc"]}</p><ol>'
                + ''.join(f'<li><a href="#{sid}">{inline(t)}</a></li>' for sid, t in toc) + '</ol></nav>')
    alternates = ''.join(f'<link rel="alternate" hreflang="{HTML_LANG[l]}" href="../{l}/{"" if active == "guide" else "changelog.html"}">'
                         for l in LANGS)
    return f'''<!DOCTYPE html>
<html lang="{HTML_LANG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="theme-color" content="#B8860B">
{alternates}
<link rel="icon" href="../favicon.png">
<link rel="stylesheet" href="../style.css">
{ANALYTICS}
</head>
<body>
<header class="top">
  <div class="bar">
    <a class="brand" href="./"><img src="../favicon.png" alt="" width="28" height="28">WuwaGoods</a>
    <nav class="tabs">{nav}</nav>
    <nav class="langs" aria-label="Language">{other}</nav>
  </div>
</header>
<div class="wrap{" with-toc" if toc else ""}">
{side}
<main id="top">
{body}
<p class="totop"><a href="#top">↑ {ui["top"]}</a></p>
</main>
</div>
<footer>{html.escape(ui["footer"])}</footer>
<script>
document.querySelectorAll('.langs a').forEach(function(a){{a.addEventListener('click',function(){{try{{localStorage.setItem('lang',a.dataset.lang)}}catch(e){{}}}})}});
</script>
</body>
</html>
'''


def changelog_body(lang, data):
    ui = UI[lang]
    parts = [f'<h1>{ui["changelog_title"]}</h1>', f'<p>{ui["changelog_desc"]}</p>']
    toc = []
    for v in data['versions']:
        sid = 'v' + v['version'].replace('.', '-')
        toc.append((sid, 'v' + v['version']))
        parts.append(f'<section class="version"><h2 id="{sid}"><a class="anchor" href="#{sid}">v{v["version"]}</a></h2>')
        for s in v['sections']:
            parts.append(f'<h3>{html.escape(s["title"][lang])}</h3><ul>')
            parts += [f'<li>{html.escape(i[lang]).replace(chr(10), "<br>")}</li>' for i in s['items']]
            parts.append('</ul>')
        parts.append('</section>')
    return '\n'.join(parts), toc


def changelog_md(data):
    lines = ['# WuwaGoods 변경점 / Changelog', '',
             '버전별 변경점이에요. 사이트에서는 한국어 · English · 日本語 · 简体中文 으로 볼 수 있어요: '
             'https://wuwa-notices.vercel.app/ko/changelog.html', '']
    for v in data['versions']:
        lines += [f'## v{v["version"]}', '']
        for s in v['sections']:
            lines += [f'### {s["title"]["ko"]} / {s["title"]["en"]}', '']
            for i in s['items']:
                lines.append(f'- {i["ko"]}'.replace('\n', ' '))
                lines.append(f'  - {i["en"]}'.replace('\n', ' '))
            lines.append('')
    return '\n'.join(lines)


REDIRECT = '''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>WuwaGoods 사용 가이드 · User guide</title>
<meta name="description" content="WuwaGoods 사용 가이드 · User guide · 使い方ガイド · 使用指南">
<meta name="theme-color" content="#B8860B">
<link rel="icon" href="favicon.png">
<link rel="stylesheet" href="style.css">
%s
<script>
(function () {
  var langs = ['ko', 'en', 'ja', 'zh'];
  function pick(v) {
    if (!v) return null;
    v = String(v).toLowerCase();
    if (v.indexOf('zh') === 0) return 'zh';
    v = v.slice(0, 2);
    return langs.indexOf(v) >= 0 ? v : null;
  }
  var q = pick(new URLSearchParams(location.search).get('lang'));
  var saved = null;
  try { saved = pick(localStorage.getItem('lang')); } catch (e) {}
  var nav = null, list = navigator.languages || [navigator.language];
  for (var i = 0; i < list.length && !nav; i++) nav = pick(list[i]);
  var lang = q || saved || nav || 'en';
  location.replace('/' + lang + '/' + location.hash);
})();
</script>
</head>
<body>
<main class="pick">
<h1>WuwaGoods</h1>
<p><a href="/ko/">한국어</a> · <a href="/en/">English</a> · <a href="/ja/">日本語</a> · <a href="/zh/">简体中文</a></p>
</main>
</body>
</html>
''' % ANALYTICS


def main():
    data = json.load(open(os.path.join(ROOT, 'changelog.json'), encoding='utf-8'))
    for lang in LANGS:
        meta, body, toc = markdown(open(os.path.join(ROOT, 'guide', lang + '.md'), encoding='utf-8').read(), lang)
        os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
        write(os.path.join(lang, 'index.html'), page(lang, meta['title'], meta['description'], body, 'guide', toc))
        cbody, ctoc = changelog_body(lang, data)
        write(os.path.join(lang, 'changelog.html'),
              page(lang, UI[lang]['changelog_title'], UI[lang]['changelog_desc'], cbody, 'changelog', ctoc))
        # 가이드 안 #링크가 실제 제목을 가리키는지 확인한다
        ids = set(re.findall(r'id="([^"]+)"', body))
        for ref in re.findall(r'href="#([^"]+)"', body):
            if ref not in ids:
                sys.exit(f'{lang}: 없는 제목으로 가는 링크 #{ref}')
    write('index.html', REDIRECT)
    write('CHANGELOG.md', changelog_md(data))
    print('완료:', ', '.join(f'{l}/index.html {l}/changelog.html' for l in LANGS))


def write(rel, text):
    with open(os.path.join(ROOT, rel), 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


if __name__ == '__main__':
    main()
