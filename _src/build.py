#!/usr/bin/env python3
"""Build the static memori site. Run: python3 _src/build.py [--out FOLDER]

Copy lives in copy_ja.py, copy_en.py and copy_zh.py. privacy.html, CNAME and
assets/ are maintained by hand and are never written here. Folders starting
with an underscore are not published by GitHub Pages.
"""
import argparse
import json
from html import escape
from pathlib import Path
import re

import copy_en
import copy_ja
import copy_zh

SRC = Path(__file__).resolve().parent
SITE = 'https://memori.zhangshifeng.dev/'
MAIL = 'f.shera.09@gmail.com'
EULA = 'https://www.apple.com/legal/internet-services/itunes/dev/stdeula/'
UPDATED = '2026-12-29'
PRIVACY = {'ja': 'ja/privacy/', 'en': 'en/privacy/', 'zh-hans': 'privacy.html'}  # The Chinese address is registered in App Store Connect.
LANGS = [('ja', copy_ja.T), ('en', copy_en.T), ('zh-hans', copy_zh.T)]
TOPIC_ICONS = ('coffee weather tram notebook ginkgo bubbles shop wallet college microscope chart '
               'seedling laptop heart houses scales masks atom').split()


def articles():
    """Guide articles: _src/ja/guide/<slug>.html, first line <!-- {"title", "description", "date", "ct"} -->.

    Optional keys: "headline" (longer text for the title tag) and "updated"."""
    found = []
    for path in sorted((SRC / 'ja' / 'guide').glob('[!_]*.html')):
        head, body = path.read_text().split('\n', 1)
        meta = json.loads(re.fullmatch(r'<!--\s*(\{.*\})\s*-->', head.strip()).group(1))
        found.append(dict(meta, slug=path.stem, body=body.strip()))
    return sorted(found, key=lambda a: a['date'], reverse=True)


def address(code, page):
    """Path of a page in one language, relative to the site root."""
    return PRIVACY[code] if page == 'privacy/' else f'{code}/{page}'


def head(t, title, desc, url, up, alternates, ld=None, kind='website', ct='website'):
    links = ''
    if alternates is not None:
        links = ''.join(f'<link rel="alternate" hreflang="{T["lang"]}" href="{SITE}{address(code, alternates)}">\n' for code, T in LANGS)
        links += f'<link rel="alternate" hreflang="x-default" href="{SITE}{address("ja", alternates)}">\n'
    code = t['lang'].lower()
    locale = {'ja': 'ja_JP', 'en': 'en_US', 'zh-hans': 'zh_CN'}[code]
    data = f'<script type="application/ld+json">\n{json.dumps(ld, ensure_ascii=False, indent=1)}\n</script>\n' if ld else ''
    return f'''<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{SITE}{url}">
{links}<meta name="apple-itunes-app" content="app-id=6846649338, affiliate-data=pt=128653551&amp;ct={ct}">
<meta name="theme-color" content="#f6f0e6">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="memori">
<meta property="og:locale" content="{locale}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:image" content="{SITE}assets/og-{code}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{escape(t['og'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{up}assets/favicon.png">
<link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
<link rel="stylesheet" href="{up}assets/site.css">
{data}</head>
'''


def top(t, up, page, guide):
    """page is '' for a home page, 'support/' or 'privacy/'."""
    code = t['lang'].lower()
    home = f'{up}{code}/'
    langs = ''.join(f'<a href="{up}{address(c, page)}" lang="{T["lang"]}" hreflang="{T["lang"]}"' +
                    (' aria-current="true"' if c == code else '') + f'>{T["name"]}</a>' for c, T in LANGS)
    extra = f'<a href="{home}guide/">{t["guide"]}</a>' if guide and code == 'ja' else ''
    current = ' aria-current="page"' if page == 'support/' else ''
    return f'''<a class="skip" href="#main">{t['skip']}</a>
<header class="top"><div class="wrap"><a class="brand" href="{home}" aria-label="{t['home']}">memori</a>
<nav><a href="{home}#price">{t['price']}</a>{extra}<a href="{home}support/"{current}>{t['support']}</a>{langs}</nav></div></header>
'''


def foot(t, up):
    code = t['lang'].lower()
    return f'''<footer class="foot"><div class="wrap"><a href="{up}{code}/support/">{t['support']}</a><a href="{up}{PRIVACY[code]}">{t['privacy']}</a><a href="{EULA}">{t['terms']}</a><a href="mailto:{MAIL}">{MAIL}</a><p>© 2026 SHIFENG ZHANG</p></div></footer>
</body>
</html>
'''


def shot(t, up, name, alt, lazy=True):
    load = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return f'<div class="phone"><img src="{up}assets/shots/{t["shots"]}-{name}.webp" width="660" height="1434" alt="{escape(alt)}"{load}></div>'


def scene(t, up, n, name, alt):
    return f'''<div class="scene s{n}">{shot(t, up, name, alt)}<img class="ground" src="{up}assets/paper/ground-{n}.webp" width="1100" height="733" alt="" loading="lazy"></div>'''


def card(t, w):
    term, ipa, part, definition, meaning, example, tail = w
    tr = f'<p class="tr">{meaning}</p>' if meaning else ''
    return f'''<li class="word"><h3 lang="en">{term}</h3><p class="ipa" lang="en">/{ipa}/</p>
<p class="def" lang="en"><i>{part}</i> {definition}</p>
<details><summary>{t['reveal']}</summary>{tr}<p class="ex"><span lang="en">{example}</span><span>{tail}</span></p></details></li>
'''


def pairs(items):
    return '<dl class="list">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in items) + '</dl>'


def faqs(items):
    return '<div class="faq">' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>\n' for q, a in items) + '</div>'


def app_data(t):
    code = t['lang'].lower()
    offers = [{'@type': 'Offer', 'name': t['free_t'], 'price': '0', 'priceCurrency': 'JPY'}]
    offers += [{'@type': 'Offer', 'name': f'memori Pro {a}', 'price': re.sub(r'\D', '', b), 'priceCurrency': 'JPY'} for a, b in t['prices']]
    return {'@context': 'https://schema.org', '@type': 'MobileApplication', 'name': 'memori',
            'description': t['lead'], 'url': f'{SITE}{code}/', 'inLanguage': t['lang'],
            'image': f'{SITE}assets/icon-512.png', 'screenshot': f'{SITE}assets/shots/{t["shots"]}-study.webp',
            'applicationCategory': 'EducationalApplication', 'operatingSystem': 'iOS 18.0 or later',
            'installUrl': t['store'], 'featureList': t['feat'], 'offers': offers,
            'author': {'@type': 'Person', 'name': 'SHIFENG ZHANG'}}


def home(t, up, guide):
    code = t['lang'].lower()
    store = escape(t['store'])
    get = f'<a class="get" href="{store}">{t["get"]}</a><p class="facts">{t["facts"]}</p>'
    exams = ''.join(f'<li><img src="{up}assets/icons/{i}.webp" width="144" height="144" alt="" loading="lazy"><span><b>{a}</b><small>{b}</small></span></li>' for i, a, b in t['exams'])
    topics = ''.join(f'<li><img src="{up}assets/icons/{i}.webp" width="144" height="144" alt="" loading="lazy">{a}</li>' for i, a in zip(TOPIC_ICONS, t['topics'], strict=True))
    li = lambda items: ''.join(f'<li>{x}</li>' for x in items)
    prices = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in t['prices'])
    return head(t, t['title'], t['desc'], f'{code}/', up, '', app_data(t)) + f'''<body>
{top(t, up, '', guide)}<main id="main">
<section class="hero"><div class="wrap">
<div class="copy"><h1>{t['h1']}</h1><p class="lead">{t['lead']}</p>{get}</div>
<div class="book">{shot(t, up, 'study', t['shot1'], lazy=False)}<img class="town" src="{up}assets/paper/town.webp" width="1300" height="846" alt=""></div>
</div></section>

<section class="part"><div class="wrap"><h2>{t['try_h']}</h2><p class="intro">{t['try_p']}</p>
<ul class="words">
{''.join(card(t, w) for w in t['words'])}</ul><p class="fine">{t['try_note']}</p></div></section>

<section class="part"><div class="wrap"><div class="duo">
{scene(t, up, 2, 'exams', t['shot2'])}
<div><h2>{t['books_h']}</h2><p class="intro">{t['books_p']}</p><ul class="exams">{exams}</ul><p class="fine">{t['fine']}</p></div></div>
<div class="topicbox"><h3>{t['topics_h']}</h3><ul class="topics">{topics}</ul></div></div></section>

<section class="part"><div class="wrap duo flip">
{scene(t, up, 3, 'quiz', t['shot3'])}
<div><h2>{t['rec_h']}</h2><p class="intro">{t['rec_p']}</p><ol class="spacing">{li(t['days'])}</ol><p class="fine">{t['days_note']}</p>{pairs(t['rec'])}</div></div></section>

<section class="part"><div class="wrap duo">
{scene(t, up, 4, 'reminders', t['shot4'])}
<div><h2>{t['day_h']}</h2><p class="intro">{t['day_p']}</p>{pairs(t['day'])}</div></div></section>

<section class="part" id="price"><div class="wrap"><h2>{t['plan_h']}</h2><p class="intro">{t['plan_p']}</p>
<div class="plans"><div class="plan"><h3>{t['free_t']}</h3><ul>{li(t['free'])}</ul></div>
<div class="plan pro"><h3>{t['pro_t']}</h3><ul>{li(t['pro'])}</ul><dl class="prices">{prices}</dl></div></div>
<p class="fine">{t['plan_note']}</p></div></section>

<section class="part" id="faq"><div class="wrap"><h2>{t['faq']}</h2>{faqs(t['faqs'])}</div></section>

<section class="part" id="support"><div class="wrap"><div class="help"><div><h2>{t['help_h']}</h2><p>{t['help_p']}</p></div>
<p class="links"><a href="{up}{code}/support/">{t['help_a']}</a><a href="mailto:{MAIL}">{MAIL}</a></p></div></div></section>

<section class="night"><div class="wrap"><div><h2>{t['night_h']}</h2><p class="lead">{t['night_p']}</p>{get}</div>
{scene(t, up, 5, 'night-next', t['shot5'])}</div></section>
</main>
''' + foot(t, up)


def support(t, guide):
    up, code = '../../', t['lang'].lower()
    return head(t, t['s_title'], t['s_desc'], f'{code}/support/', up, 'support/') + f'''<body class="plain">
{top(t, up, 'support/', guide)}<main id="main"><h1>{t['s_h']}</h1><p>{t['s_p']}</p>
{faqs(t['s'])}
<section class="help" id="contact"><div><h2>{t['s_mail_h']}</h2><p>{t['s_mail']}</p></div><p class="links"><a href="mailto:{MAIL}">{MAIL}</a></p></section>
</main>
''' + foot(t, up)


def privacy(t, guide):
    up, code = '../../', t['lang'].lower()
    sections = ''.join(f'<section><h2>{q}</h2><p>{a}</p></section>\n' for q, a in t['p'])
    return head(t, t['p_title'], t['p_desc'], PRIVACY[code], up, 'privacy/') + f'''<body class="plain">
{top(t, up, 'privacy/', guide)}<main id="main"><h1>{t['p_h']}</h1><p>{t['p_date']}</p>
{sections}<section class="help" id="contact"><div><h2>{t['p_mail_h']}</h2><p>{t['p_mail']}</p></div><p class="links"><a href="mailto:{MAIL}">{MAIL}</a></p></section>
</main>
''' + foot(t, up)


def day(date):
    y, m, d = date.split('-')
    return f'<time datetime="{date}">{y}年{int(m)}月{int(d)}日</time>'


def article(t, a):
    up, url = '../../../', f'ja/guide/{a["slug"]}/'
    updated = a.get('updated', a['date'])
    ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': a['title'], 'description': a['description'],
          'image': f'{SITE}assets/og-ja.jpg', 'datePublished': a['date'], 'dateModified': updated, 'inLanguage': 'ja',
          'mainEntityOfPage': SITE + url, 'author': {'@type': 'Person', 'name': 'SHIFENG ZHANG'}}
    store = escape(t['store'].replace('ct=website', f'ct={a["ct"]}'))
    dates = f'公開日 {day(a["date"])}' + (f'・更新日 {day(updated)}' if updated != a['date'] else '')
    return head(t, a.get('headline', a['title']) + '｜memori', a['description'], url, up, None, ld, 'article', a['ct']) + f'''<body class="plain">
{top(t, up, '', True)}<main id="main"><p><a href="../">ガイド一覧</a></p><h1>{escape(a['title'])}</h1><p class="fine">SHIFENG ZHANG（memori開発者）・{dates}</p>
<article class="article">
{a['body'].replace('{up}', up)}
</article>
<section class="help"><div><h2>memori</h2><p>{t['lead']}</p><p class="fine">{t['facts']}</p></div><p class="links"><a class="get" href="{store}">{t['get']}</a><a href="{up}ja/">{t['home']}</a></p></section>
</main>
''' + foot(t, up)


def guide_index(t, items):
    rows = ''.join(f'<div><dt><a href="{a["slug"]}/">{escape(a["title"])}</a></dt><dd>{escape(a["description"])}</dd></div>' for a in items)
    return head(t, '英単語の覚え方ガイド｜memori', '英単語の復習のしかたや、iPhoneを使った覚え方についての記事をまとめています。', 'ja/guide/', '../../', None) + f'''<body class="plain">
{top(t, '../../', '', True)}<main id="main"><h1>英単語の覚え方ガイド</h1><dl class="list">{rows}</dl></main>
''' + foot(t, '../../')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=SRC.parent)
    out = parser.parse_args().out
    posts = articles()
    pages = {'index.html': home(copy_ja.T, '', posts)}  # Same text as /ja/, which is its canonical address.
    for code, t in LANGS:
        pages[f'{code}/index.html'] = home(t, '../', posts)
        pages[f'{code}/support/index.html'] = support(t, posts)
        if code != 'zh-hans':  # privacy.html is maintained by hand.
            pages[f'{PRIVACY[code]}index.html'] = privacy(t, posts)
    if posts:
        pages['ja/guide/index.html'] = guide_index(copy_ja.T, posts)
        pages |= {f'ja/guide/{a["slug"]}/index.html': article(copy_ja.T, a) for a in posts}
    urls = [(f'{c}/{p}', UPDATED) for p in ('', 'support/') for c, _ in LANGS] + [('ja/privacy/', UPDATED), ('en/privacy/', UPDATED), ('privacy.html', UPDATED)]
    urls += ([('ja/guide/', max(a.get('updated', a['date']) for a in posts))] if posts else []) + [(f'ja/guide/{a["slug"]}/', a.get('updated', a['date'])) for a in posts]
    pages['sitemap.xml'] = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                            ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in urls) + '</urlset>\n')
    for name, text in pages.items():
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    print(f'{len(pages)} files written to {out}')


if __name__ == '__main__':
    main()
