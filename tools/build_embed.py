# -*- coding: utf-8 -*-
"""Build embeddable calculator widgets.

Creates, for every calculator in WIDGETS and both languages:
  * calchub/embed/<lang>/<cat>/<slug>/index.html  - calculator only, noindex
  * an "embed this calculator" block on the calculator's own page
  * calchub/<lang>/widgets/index.html            - catalogue with embed codes

Idempotent: re-run after changing a calculator page or the WIDGETS list.
    python tools/build_embed.py
"""
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent / "calchub"
BASE = "https://calc-space.online"
LANGS = ("uk", "ru")

# path -> default iframe height in px (measured at 760 px width, two-column layout)
WIDGETS = {
    "finance/deposit": 820,
    "finance/credit": 970,
    "finance/mortgage": 1900,
    "finance/fop": 800,
    "finance/customs": 850,
    "finance/vat": 530,
    "finance/salary": 580,
    "finance/alimony": 770,
}

T = {
    "uk": dict(
        by="Калькулятор від",
        offer="Вставити цей калькулятор на свій сайт",
        offer_p="Безкоштовно і без реклами. Скопіюйте код і вставте його в HTML-блок своєї сторінки "
                "(WordPress — блок «Довільний HTML», Tilda — блок T123). Ставки й формули ми оновлюємо самі, "
                "висота віджета підлаштовується автоматично.",
        copy="Скопіювати код", copied="Скопійовано ✓", all="Усі віджети →",
        w_title="Безкоштовні калькулятори для сайту — віджети | CalcSpace",
        w_desc="Вставте калькулятор депозиту, кредиту, іпотеки, ФОП, розмитнення, ПДВ, зарплати чи аліментів "
               "на свій сайт. Безкоштовно, без реклами, з актуальними ставками.",
        w_h1="Калькулятори для вашого сайту",
        w_sub="Безкоштовні віджети з актуальними українськими ставками — вставляються одним кодом",
        home="Головна", crumb="Віджети для сайтів",
        w_intro=[
            "Додайте на свій сайт готовий калькулятор: відвідувачі рахують платежі, податки чи доходи, "
            "не залишаючи вашої сторінки. Віджети безкоштовні, без реклами та реєстрації.",
            "Ставки, мінімальна зарплата, прожитковий мінімум і податки змінюються щороку — ми оновлюємо "
            "калькулятори самі, тож вам не доведеться нічого виправляти.",
        ],
        how_h="Як встановити",
        how=[
            "Натисніть «Скопіювати код» під потрібним калькулятором.",
            "Вставте код у HTML-блок сторінки: WordPress — блок «Довільний HTML», Tilda — блок T123 «HTML-код», "
            "інші CMS — режим редагування HTML.",
            "Збережіть сторінку. Віджет сам підлаштовує висоту під ширину вашого сайту та мобільні екрани.",
        ],
        cond_h="Умови",
        cond=[
            "Віджети безкоштовні для будь-яких сайтів, зокрема комерційних.",
            "Ми не збираємо дані, які відвідувачі вводять у калькулятор: усі розрахунки виконуються в браузері.",
            "Будемо вдячні, якщо ви залишите під віджетом посилання на CalcSpace — так ми можемо й далі "
            "безкоштовно оновлювати калькулятори.",
        ],
        list_h="Доступні калькулятори", preview="Переглянути віджет",
        need="Потрібен інший калькулятор або своє оформлення? <a href=\"/uk/contact/\">Напишіть нам</a>.",
    ),
    "ru": dict(
        by="Калькулятор от",
        offer="Вставить этот калькулятор на свой сайт",
        offer_p="Бесплатно и без рекламы. Скопируйте код и вставьте его в HTML-блок своей страницы "
                "(WordPress — блок «Произвольный HTML», Tilda — блок T123). Ставки и формулы мы обновляем сами, "
                "высота виджета подстраивается автоматически.",
        copy="Скопировать код", copied="Скопировано ✓", all="Все виджеты →",
        w_title="Бесплатные калькуляторы для сайта — виджеты | CalcSpace",
        w_desc="Вставьте калькулятор депозита, кредита, ипотеки, ФЛП, растаможки, НДС, зарплаты или алиментов "
               "на свой сайт. Бесплатно, без рекламы, с актуальными ставками.",
        w_h1="Калькуляторы для вашего сайта",
        w_sub="Бесплатные виджеты с актуальными украинскими ставками — вставляются одним кодом",
        home="Главная", crumb="Виджеты для сайтов",
        w_intro=[
            "Добавьте на свой сайт готовый калькулятор: посетители считают платежи, налоги или доходы, "
            "не покидая вашей страницы. Виджеты бесплатные, без рекламы и регистрации.",
            "Ставки, минимальная зарплата, прожиточный минимум и налоги меняются каждый год — мы обновляем "
            "калькуляторы сами, так что вам не придётся ничего исправлять.",
        ],
        how_h="Как установить",
        how=[
            "Нажмите «Скопировать код» под нужным калькулятором.",
            "Вставьте код в HTML-блок страницы: WordPress — блок «Произвольный HTML», Tilda — блок T123 «HTML-код», "
            "другие CMS — режим редактирования HTML.",
            "Сохраните страницу. Виджет сам подстраивает высоту под ширину вашего сайта и мобильные экраны.",
        ],
        cond_h="Условия",
        cond=[
            "Виджеты бесплатны для любых сайтов, в том числе коммерческих.",
            "Мы не собираем данные, которые посетители вводят в калькулятор: все расчёты выполняются в браузере.",
            "Будем благодарны, если вы оставите под виджетом ссылку на CalcSpace — так мы сможем и дальше "
            "бесплатно обновлять калькуляторы.",
        ],
        list_h="Доступные калькуляторы", preview="Посмотреть виджет",
        need="Нужен другой калькулятор или своё оформление? <a href=\"/ru/contact/\">Напишите нам</a>.",
    ),
}

GTM = """  <script async src="https://www.googletagmanager.com/gtm.js?id=GTM-MZZGBCQ4"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
  </script>
"""

RESIZE = """<script>
(function(){
  var el=document.querySelector('.embed');
  function send(){parent.postMessage({calcspace:1,h:Math.ceil(el.getBoundingClientRect().height)},'*');}
  if(window.ResizeObserver)new ResizeObserver(send).observe(el);
  window.addEventListener('load',send);send();
})();
</script>"""


def rd(p):
    return p.read_text(encoding="utf-8")


def wr(p, s):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding="utf-8", newline="\n")


def block_end(s, start):
    """Index just after the <div> that starts at `start` (balanced)."""
    depth = 0
    for m in re.finditer(r"<(/?)div\b", s[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return s.index(">", start + m.start()) + 1
    raise ValueError("unbalanced div")


def txt(rx, s):
    m = re.search(rx, s, re.S)
    return html.unescape(re.sub(r"<[^>]+>|\s+", " ", m.group(1))).strip() if m else ""


def parse(lang, path):
    s = rd(ROOT / lang / path / "index.html")
    a = s.index('<div class="calc-layout"')
    parts = [(a, block_end(s, a))]
    js = re.findall(r"<script>([\s\S]*?)</script>", s)[-1]
    lay = s[parts[0][0]:parts[0][1]]
    for i in sorted(set(re.findall(r"getElementById\('([^']+)'\)", js))):
        if any(f'id="{i}"' in s[x:y] for x, y in parts):
            continue
        m = re.search(r'<div id="%s"' % re.escape(i), s)
        if not m:
            continue  # nested element of an already-included block, checked below
        parts.append((m.start(), block_end(s, m.start())))
    body = "\n".join(s[x:y] for x, y in sorted(parts))
    for i in set(re.findall(r"getElementById\('([^']+)'\)", js)):
        assert f'id="{i}"' in body, (lang, path, i)
    return dict(
        src=s, body=body, js=js, end=max(y for _, y in parts),
        h1=txt(r"<h1[^>]*>(.*?)</h1>", s),
        sub=txt(r"</h1>\s*<p[^>]*>(.*?)</p>", s),
        icon=txt(r'<div style="font-size:44px;margin-bottom:10px;">(.*?)</div>', s),
    )


def snippet(lang, path, info):
    url = f"{BASE}/{lang}/{path}/"
    by = T[lang]["by"]
    return (f'<iframe src="{BASE}/embed/{lang}/{path}/" title="{html.escape(info["h1"])}" loading="lazy" '
            f'style="width:100%;max-width:820px;height:{WIDGETS[path]}px;border:0"></iframe>\n'
            f'<p style="font-size:13px;margin:4px 0 16px">{html.escape(info["h1"])} — {by.split()[-1]} '
            f'<a href="{url}">CalcSpace</a></p>\n'
            f'<script async src="{BASE}/assets/js/embed.js"></script>')


def copy_btn(lang):
    t = T[lang]
    return (f'<button type="button" class="embed-copy" onclick="var a=this.previousElementSibling;a.select();'
            f'(navigator.clipboard?navigator.clipboard.writeText(a.value):Promise.resolve(document.execCommand(\'copy\')));'
            f'this.textContent=\'{t["copied"]}\'">{t["copy"]}</button>')


def embed_page(lang, path, info):
    cat = path.split("/")[0]
    url = f"{BASE}/{lang}/{path}/"
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
{GTM}  <title>{html.escape(info["h1"])} — CalcSpace</title>
  <meta name="robots" content="noindex, follow">
  <link rel="canonical" href="{url}">
  <link rel="icon" href="/favicon.ico" sizes="48x48">
  <link rel="stylesheet" href="/assets/css/style.css">
  <style>
    body{{background:transparent;margin:0}}
    .embed{{padding:4px}}
    .embed-title{{font-size:18px;font-weight:800;color:var(--{cat}-primary);margin:0 0 10px}}
    .embed .calc-layout{{gap:16px;margin-bottom:8px;grid-template-columns:minmax(0,1fr)}}
    .embed input,.embed select{{min-width:0;max-width:100%}}
    .embed .calc-card,.embed .result-card{{padding:20px}}
    @media (min-width:640px){{.embed .calc-layout{{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}}}
    .embed .section-title{{font-size:18px!important}}
    .embed-brand{{font-size:13px;color:var(--text-light);text-align:right;padding:2px 4px}}
    .embed-brand a{{color:var(--{cat}-primary);font-weight:700}}
  </style>
</head>
<body>
<div class="embed">
<div class="embed-title">{info["icon"]} {html.escape(info["h1"])}</div>
{info["body"]}
<div class="embed-brand">{T[lang]["by"]} <a href="{url}?utm_source=widget&amp;utm_medium=embed" target="_blank" rel="noopener">CalcSpace</a></div>
</div>
<script>Element.prototype.scrollIntoView=function(){{}};</script>
<script src="/assets/js/main.js"></script>
<script>{info["js"]}</script>
{RESIZE}
</body>
</html>
"""


def offer_block(lang, path, info):
    t = T[lang]
    code = html.escape(snippet(lang, path, info))
    return (f'\n  <!-- EMBED-OFFER -->\n  <details class="embed-offer">\n'
            f'    <summary>📎 {t["offer"]}</summary>\n'
            f'    <p>{t["offer_p"]}</p>\n'
            f'    <textarea readonly rows="5" aria-label="{t["copy"]}">{code}</textarea>\n'
            f'    {copy_btn(lang)}\n'
            f'    <a class="embed-all" href="/{lang}/widgets/">{t["all"]}</a>\n'
            f'  </details>\n  <!-- /EMBED-OFFER -->')


def add_offer(lang, path, info):
    p = ROOT / lang / path / "index.html"
    s = re.sub(r"\n  <!-- EMBED-OFFER -->.*?<!-- /EMBED-OFFER -->", "", rd(p), flags=re.S)
    info = parse_src(s, info)
    s = s[:info["end"]] + offer_block(lang, path, info) + s[info["end"]:]
    wr(p, s)


def parse_src(s, info):
    # recompute insertion point on the cleaned source
    a = s.index('<div class="calc-layout"')
    end = block_end(s, a)
    for i in set(re.findall(r"getElementById\('([^']+)'\)", info["js"])):
        m = re.search(r'<div id="%s"' % re.escape(i), s)
        if m and m.start() > a:
            end = max(end, block_end(s, m.start()))
    return dict(info, end=end)


def widgets_page(lang, infos):
    t = T[lang]
    tpl = rd(ROOT / lang / "about" / "index.html")
    url = f"{BASE}/{lang}/widgets/"
    other = "ru" if lang == "uk" else "uk"
    s = tpl.replace(f"{BASE}/{lang}/about/", url).replace(f"{BASE}/{other}/about/", f"{BASE}/{other}/widgets/")
    s = s.replace(f'href="/{lang}/about/" hreflang', f'href="/{lang}/widgets/" hreflang') \
         .replace(f'href="/{other}/about/" hreflang', f'href="/{other}/widgets/" hreflang')
    s = re.sub(r"<title>.*?</title>", f"<title>{t['w_title']}</title>", s, count=1)
    for prop in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        s = re.sub(r'(<meta %s content=")[^"]*(")' % prop, lambda m: m.group(1) + t["w_desc"] + m.group(2), s, count=1)
    for prop in ('property="og:title"', 'name="twitter:title"'):
        s = re.sub(r'(<meta %s content=")[^"]*(")' % prop, lambda m: m.group(1) + t["w_h1"] + " — CalcSpace" + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:image:alt" content=")[^"]*(")', lambda m: m.group(1) + t["w_h1"] + m.group(2), s, count=1)
    # JSON-LD: replace both blocks
    ld = (f'  <script type="application/ld+json">\n  {{"@context":"https://schema.org","@type":"WebPage",'
          f'"name":"{t["w_h1"]}","url":"{url}","inLanguage":"{lang}","description":"{t["w_desc"]}",'
          f'"publisher":{{"@type":"Organization","name":"CalcSpace","url":"{BASE}/"}}}}\n  </script>\n'
          f'  <script type="application/ld+json">\n  {{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":['
          f'{{"@type":"ListItem","position":1,"name":"{t["home"]}","item":"{BASE}/{lang}/"}},'
          f'{{"@type":"ListItem","position":2,"name":"{t["crumb"]}","item":"{url}"}}]}}\n  </script>\n')
    s = re.sub(r'  <script type="application/ld\+json">.*?</script>\n  <script type="application/ld\+json">.*?</script>\n',
               lambda m: ld, s, count=1, flags=re.S)
    s = re.sub(r'(<nav class="breadcrumb">.*?<span class="sep">›</span>\s*<span>)[^<]*(</span>)',
               lambda m: m.group(1) + t["crumb"] + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'(<div style="font-size:44px;margin-bottom:10px;">)[^<]*(</div>)', lambda m: m.group(1) + "🧩" + m.group(2), s, count=1)
    s = re.sub(r"(<h1[^>]*>)[^<]*(</h1>)", lambda m: m.group(1) + t["w_h1"] + m.group(2), s, count=1)
    s = re.sub(r"(</h1>\s*<p[^>]*>)[^<]*(</p>)", lambda m: m.group(1) + t["w_sub"] + m.group(2), s, count=1)
    cards = []
    for path, info in infos:
        cards.append(
            f'      <div class="widget-item">\n'
            f'        <h3>{info["icon"]} <a href="/{lang}/{path}/">{html.escape(info["h1"])}</a></h3>\n'
            f'        <p>{html.escape(info["sub"])} · <a href="/embed/{lang}/{path}/" target="_blank" rel="noopener nofollow">{t["preview"]}</a></p>\n'
            f'        <textarea readonly rows="5" aria-label="{t["copy"]}">{html.escape(snippet(lang, path, info))}</textarea>\n'
            f'        {copy_btn(lang)}\n'
            f'      </div>')
    li = lambda xs: "\n".join(f"        <li>{x}</li>" for x in xs)
    main = (f'<main class="main">\n  <div style="max-width:860px;margin:0 auto;">\n'
            f'    <section class="seo-block" style="margin-bottom:32px;">\n'
            + "".join(f"      <p>{p}</p>\n" for p in t["w_intro"]) +
            f'      <h2>{t["how_h"]}</h2>\n      <ol>\n{li(t["how"])}\n      </ol>\n'
            f'      <h2>{t["cond_h"]}</h2>\n      <ul>\n{li(t["cond"])}\n      </ul>\n'
            f'    </section>\n'
            f'    <section class="seo-block" style="margin-bottom:40px;">\n      <h2>{t["list_h"]}</h2>\n'
            + "\n".join(cards) +
            f'\n      <p style="margin-top:24px">{t["need"]}</p>\n    </section>\n  </div>\n</main>')
    s = re.sub(r"<main class=\"main\">.*?</main>", lambda m: main, s, count=1, flags=re.S)
    assert "/about/" not in s.split("<footer")[0].split("</head>")[0], "about URL left in head"
    wr(ROOT / lang / "widgets" / "index.html", s)


def main():
    for lang in LANGS:
        infos = []
        for path in WIDGETS:
            info = parse(lang, path)
            wr(ROOT / "embed" / lang / path / "index.html", embed_page(lang, path, info))
            add_offer(lang, path, info)
            infos.append((path, info))
        widgets_page(lang, infos)
        print(lang, "widgets:", len(infos))


if __name__ == "__main__":
    main()
