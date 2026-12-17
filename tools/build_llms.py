# -*- coding: utf-8 -*-
"""Build calchub/llms.txt (llmstxt.org format) from the Ukrainian calculator pages.

Run after adding or renaming calculators:  python tools/build_llms.py
"""
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent / "calchub"
BASE = "https://calc-space.online"
CATS = [
    ("finance", "Фінанси та податки"),
    ("health", "Здоров'я"),
    ("construction", "Будівництво та ремонт"),
    ("math", "Математика"),
    ("converter", "Конвертери"),
    ("other", "Інше"),
]


def text(rx, s):
    m = re.search(rx, s, re.S)
    return html.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else ""


def main():
    out = [
        "# CalcSpace",
        "",
        "> Безкоштовні онлайн-калькулятори українською та російською мовами з актуальними "
        "українськими ставками й правилами: податки, ФОП, кредити, депозити, зарплата, "
        "аліменти, розмитнення, будівельні матеріали, здоров'я, конвертери одиниць.",
        "",
        "Усі розрахунки виконуються в браузері. Кожна сторінка містить формулу, приклад "
        "розрахунку, відповіді на часті запитання та джерела. Російськомовна версія кожного "
        "калькулятора доступна за тією самою адресою з /ru/ замість /uk/.",
        "",
    ]
    total = 0
    for cat, title in CATS:
        rows = []
        for idx in sorted((ROOT / "uk" / cat).glob("*/index.html")):
            s = idx.read_text(encoding="utf-8")
            name = text(r"<h1[^>]*>(.*?)</h1>", s)
            desc = text(r'<meta name="description" content="([^"]*)"', s)
            slug = idx.parent.name
            rows.append("- [%s](%s/uk/%s/%s/): %s" % (name, BASE, cat, slug, desc))
        if rows:
            out += ["## " + title, ""] + rows + [""]
            total += len(rows)
    out += [
        "## Optional",
        "",
        "- [Про проєкт](%s/uk/about/): хто робить сайт і як перевіряються дані" % BASE,
        "- [Карта сайту](%s/sitemap.xml): усі сторінки uk і ru" % BASE,
        "",
    ]
    (ROOT / "llms.txt").write_text("\n".join(out), encoding="utf-8", newline="\n")
    print("llms.txt:", total, "calculators")


if __name__ == "__main__":
    main()
