# -*- coding: utf-8 -*-
"""Maxis Visa — английская версия сайта (/en/).

Берёт готовые русские страницы из site/*.html (их делает build3.py), заменяет тексты
по словарю переводов i18n/en.json и пишет site/en/*.html. Заодно добавляет
переключатель RU/EN и hreflang на русские страницы и английские адреса в sitemap.xml.

Запуск: python3 build_en.py            — собрать английскую версию
        python3 build_en.py --extract  — выписать в i18n/en-todo.json тексты без перевода

Если на русском сайте появился новый текст, а перевода нет, страница соберётся
с русским куском и скрипт перечислит такие тексты (их нужно перевести в i18n/en.json).
"""
import os, re, json, sys, html, datetime
try:
    from bs4 import BeautifulSoup, NavigableString, Tag, Comment
except ImportError:                      # на сборке Cloudflare может не быть bs4: тогда берём готовые site/en/*.html из репозитория
    BeautifulSoup = None

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "site")
EN = os.path.join(OUT, "en")
TM_PATH = os.path.join(ROOT, "i18n", "en.json")
DOMAIN = "https://maxis-visa.com"

CYR = re.compile(r"[А-Яа-яЁё]")
INLINE = {"a", "b", "strong", "i", "em", "br", "small", "sup", "sub", "code", "u", "mark", "abbr", "span", "time", "s", "wbr"}
VOID = {"br", "wbr", "img", "input"}
SKIP = {"script", "style", "svg", "noscript"}
ATTRS = ("alt", "title", "aria-label", "placeholder")
META_TEXT = ("description", "og:title", "og:description")
PH = re.compile(r"<(/?)(\d+)(/?)>")


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


# ---------- куски текста с разметкой: теги заменяются на <1>…</1>, <2/> ----------
def to_key(el):
    tags = []

    def rec(node):
        out = []
        for ch in node.children:
            if isinstance(ch, Comment):
                continue
            if isinstance(ch, NavigableString):
                out.append(str(ch))
            elif isinstance(ch, Tag):
                tags.append(ch)
                n = len(tags)
                if ch.name in VOID:
                    out.append(f"<{n}/>")
                else:
                    out.append(f"<{n}>" + rec(ch) + f"</{n}>")
        return "".join(out)

    return norm(rec(el)), tags


def open_tag(t):
    a = "".join(f' {k}="{html.escape(" ".join(v) if isinstance(v, list) else v, quote=True)}"' if v is not None else f" {k}" for k, v in t.attrs.items())
    return f"<{t.name}{a}>"


def from_key(text, tags):
    """Перевод с <1>…</1> обратно в HTML с исходными тегами (атрибуты — из русской страницы)."""
    out, pos = [], 0
    for m in PH.finditer(text):
        out.append(html.escape(text[pos:m.start()], quote=False))
        close, n, void = m.group(1), int(m.group(2)), m.group(3)
        if n < 1 or n > len(tags):
            raise ValueError(f"нет тега {n}")
        t = tags[n - 1]
        if close:
            out.append(f"</{t.name}>")
        elif void or t.name in VOID:
            out.append(open_tag(t))
        else:
            out.append(open_tag(t))
        pos = m.end()
    out.append(html.escape(text[pos:], quote=False))
    return "".join(out)


def check_tags(src, dst):
    return sorted(PH.findall(src)) == sorted(PH.findall(dst))


def is_leaf(el):
    if el.name in SKIP or not CYR.search(el.get_text()):
        return False
    return all(d.name in INLINE for d in el.find_all(True))


def segments(soup):
    """(kind, node, key, tags) для каждого куска русского текста на странице."""
    res = []

    def walk(el):
        for ch in list(el.children):
            if isinstance(ch, Comment):
                continue
            if isinstance(ch, Tag):
                if ch.name in SKIP:
                    continue
                if is_leaf(ch):
                    k, tags = to_key(ch)
                    res.append(("el", ch, k, tags))
                else:
                    walk(ch)
            elif isinstance(ch, NavigableString) and CYR.search(ch):
                res.append(("str", ch, norm(ch), []))

    walk(soup.body if soup.body else soup)
    if soup.title and CYR.search(soup.title.get_text()):
        res.append(("title", soup.title, norm(soup.title.get_text()), []))
    for t in soup.find_all(True):
        for a in ATTRS:
            v = t.get(a)
            if isinstance(v, str) and CYR.search(v):
                res.append(("attr", (t, a), norm(v), []))
        if t.name == "meta" and (t.get("name") in META_TEXT or t.get("property") in META_TEXT):
            v = t.get("content", "")
            if CYR.search(v):
                res.append(("attr", (t, "content"), norm(v), []))
    for s in soup.find_all("script", type="application/ld+json"):
        def strings(o):
            if isinstance(o, str):
                if CYR.search(o):
                    yield norm(o)
            elif isinstance(o, dict):
                for v in o.values():
                    yield from strings(v)
            elif isinstance(o, list):
                for v in o:
                    yield from strings(v)
        for k in strings(json.loads(s.string)):
            res.append(("json", s, k, []))
    return res


# ---------- числа по-английски: 50 000 € → 50,000 €, 37,50 € → 37.50 € ----------
NUM_TH = re.compile(r"(?<![\d+])(\d{1,3})((?:[   ]\d{3})+)(?![\d])")
CUR = r"(?:[$€£]|EUR|USD|RSD|GBP|euros?|dollars?|pounds?)"


def en_numbers(s):
    s = re.sub(r"(?<=\d),(?=\d{2}\s?€)", ".", s)

    def fix(m):
        a, b = m.span()
        before, after = s[max(0, a - 3):a], s[b:b + 9]
        if re.search(CUR + r"\s?$", before) or re.match(r"\s?" + CUR, after):
            return m.group(1) + re.sub(r"[   ]", ",", m.group(2))
        return m.group(0)
    return NUM_TH.sub(fix, s)


# ---------- сборка ----------
def pages():
    return sorted(f for f in os.listdir(OUT) if f.endswith(".html") and f != "404.html")


def load_tm():
    tm = {}
    try:                                 # переводы отзывов лежат рядом с самими отзывами (reviews.py)
        import reviews
        tm.update(reviews.tm_en())
    except ImportError:
        pass
    if os.path.exists(TM_PATH):
        tm.update(json.load(open(TM_PATH, encoding="utf-8")))
    return tm


def url(f, lang):
    p = "" if f == "index.html" else f
    return f"{DOMAIN}/{p}" if lang == "ru" else f"{DOMAIN}/en/{p}"


def alt_links(f):
    return (f'<link rel="alternate" hreflang="ru" href="{url(f, "ru")}">\n'
            f'<link rel="alternate" hreflang="en" href="{url(f, "en")}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{url(f, "ru")}">\n')


def switcher(f, lang):
    if f == "index.html":
        ru = "../" if lang == "en" else "./"
        en = "./" if lang == "en" else "en/"
    else:
        ru = ("../" if lang == "en" else "") + f
        en = f if lang == "en" else "en/" + f
    cur = lambda l: ' aria-current="true" class="on"' if l == lang else ""
    return (f'<span class="lang" aria-label="Language"><a href="{ru}" hreflang="ru" lang="ru"{cur("ru")}>RU</a>'
            f'<a href="{en}" hreflang="en" lang="en"{cur("en")}>EN</a></span>')


def add_switcher(h, f, lang):
    sw = switcher(f, lang)
    h = h.replace('<div class="r"><span>', f'<div class="r">{sw}<span>', 1)
    h = h.replace('<div class="mobile-nav">', f'<div class="mobile-nav">{sw}', 1)
    return h


def ru_pages():
    """Русские страницы: hreflang и переключатель языка."""
    for f in pages():
        p = os.path.join(OUT, f)
        h = open(p, encoding="utf-8").read()
        if 'hreflang="en"' in h:
            continue
        h = h.replace('<link rel="canonical"', alt_links(f) + '<link rel="canonical"', 1)
        h = h.replace('<meta property="og:locale" content="ru_RU">', '<meta property="og:locale" content="ru_RU">\n<meta property="og:locale:alternate" content="en_US">', 1)
        open(p, "w", encoding="utf-8").write(add_switcher(h, f, "ru"))


def translate_page(h, f, tm, missing):
    soup = BeautifulSoup(h, "html.parser")
    for sel in soup.find_all("select", attrs={"name": "visa"}):
        for o in sel.find_all("option"):
            if o.get("value") is None:
                o["value"] = o.get_text()          # в CRM приходит русское название — автоответ и фильтры работают как раньше
    for kind, node, key, tags in segments(soup):
        tr = tm.get(key)
        if tr is None:
            missing.setdefault(key, f)
            continue
        if kind == "el":
            if not check_tags(key, tr):
                missing.setdefault(key, f + " (теги)")
                continue
            lead = " " if node.contents and isinstance(node.contents[0], NavigableString) and node.contents[0][:1].isspace() else ""
            tail = " " if node.contents and isinstance(node.contents[-1], NavigableString) and node.contents[-1][-1:].isspace() else ""
            frag = BeautifulSoup(lead + from_key(en_numbers(tr), tags) + tail, "html.parser")
            node.clear()
            for c in list(frag.contents):
                node.append(c)
        elif kind == "str":
            s = str(node)
            lead = s[:len(s) - len(s.lstrip())]
            tail = s[len(s.rstrip()):]
            node.replace_with(NavigableString(lead + en_numbers(tr) + tail))
        elif kind == "title":
            node.string = tr
        elif kind == "attr":
            t, a = node
            t[a] = tr
        elif kind == "json":
            data = json.loads(node.string)

            def rep(o):
                if isinstance(o, str):
                    return tm.get(norm(o), o) if CYR.search(o) else o
                if isinstance(o, dict):
                    return {k: rep(v) for k, v in o.items()}
                if isinstance(o, list):
                    return [rep(v) for v in o]
                return o
            node.string = json.dumps(rep(data), ensure_ascii=False)
    # оставшиеся числа без русских букв (цены в таблицах)
    for s in soup.find_all(string=True):
        if isinstance(s, NavigableString) and not isinstance(s, Comment) and s.parent.name not in SKIP and not s.find_parent("a", href=re.compile("^tel:")):
            n = en_numbers(str(s))
            if n != str(s):
                s.replace_with(NavigableString(n))
    for l in soup.find_all("link", rel="canonical"):
        l["href"] = url(f, "en")
    for m in soup.find_all("meta", property="og:url"):
        m["content"] = url(f, "en")
    for m in soup.find_all("meta", property="og:locale"):
        m["content"] = "en_US"
    for m in soup.find_all("meta", property="og:locale:alternate"):
        m["content"] = "ru_RU"
    soup.html["lang"] = "en"
    out = str(soup)
    out = re.sub(r'(href|src)="assets/', r'\1="../assets/', out)
    return out


def sitemap():
    today = datetime.date.today().isoformat()
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n')
    for lang in ("ru", "en"):
        for f in pages():
            if f == "politika.html":
                continue
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url(f, l)}"/>' for l in ("ru", "en"))
            sm += f'  <url><loc>{url(f, lang)}</loc><lastmod>{today}</lastmod>{alts}</url>\n'
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(sm + "</urlset>\n")


def redirects():
    p = os.path.join(OUT, "_redirects")
    if not os.path.exists(p):
        return
    lines = [l for l in open(p, encoding="utf-8").read().splitlines() if l.strip() and not l.startswith("/en/")]
    en = []
    for l in lines:
        parts = l.split()
        if len(parts) >= 3 and parts[0].startswith("/") and parts[1].startswith("/"):
            en.append(f"/en{parts[0]} /en{parts[1]} {parts[2]}")
    open(p, "w", encoding="utf-8").write("\n".join(lines + en) + "\n")


def extract():
    tm = load_tm()
    todo = {}
    for f in pages():
        soup = BeautifulSoup(open(os.path.join(OUT, f), encoding="utf-8").read(), "html.parser")
        for kind, node, key, tags in segments(soup):
            if key not in tm and key not in todo:
                todo[key] = f
    os.makedirs(os.path.dirname(TM_PATH), exist_ok=True)
    json.dump(todo, open(os.path.join(ROOT, "i18n", "en-todo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(todo), "текстов без перевода ->", "i18n/en-todo.json")


def build():
    if BeautifulSoup is None:
        ru_pages(); sitemap(); redirects()
        print("bs4 нет: английские страницы взяты готовыми из site/en/ (пересоберите локально, если меняли тексты)")
        return {}
    tm = load_tm()
    os.makedirs(EN, exist_ok=True)
    for old in os.listdir(EN):
        if old.endswith(".html"):
            os.remove(os.path.join(EN, old))
    missing = {}
    ru_pages()
    for f in pages():
        h = open(os.path.join(OUT, f), encoding="utf-8").read()
        out = translate_page(h, f, tm, missing)
        # переключатель на английской странице
        out = re.sub(r'<span aria-label="Language" class="lang">.*?</span>|<span class="lang" aria-label="Language">.*?</span>', switcher(f, "en"), out, flags=re.S)
        open(os.path.join(EN, f), "w", encoding="utf-8").write(out)
    sitemap()
    redirects()
    if missing:
        print(f"Без перевода: {len(missing)} текстов (страницы собраны с русскими кусками):")
        for k, f in list(missing.items())[:30]:
            print(" ", f, "|", k[:100])
    print("EN:", len(pages()), "страниц в site/en/")
    return missing


if __name__ == "__main__":
    if "--extract" in sys.argv:
        extract()
    else:
        build()
