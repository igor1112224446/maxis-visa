# -*- coding: utf-8 -*-
"""Maxis Visa — сайт в концепции «Терминал BEG». Запуск: python3 build3.py"""
import os, html, shutil, glob, re, datetime, json
import build as B                      # данные: визы США, UK, страны, блог, контакты, иконки
from countries import COUNTRIES
import articles as A               # статьи к страницам услуг

OUT = B.OUT
C = B.C
ic = B.ic
esc = html.escape

# ---------- очистка и ассеты ----------
for f in glob.glob(os.path.join(OUT, "*.html")):
    os.remove(f)
os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
shutil.copy(os.path.join(os.path.dirname(__file__), "terminal.css"), os.path.join(OUT, "assets", "style.css"))
shutil.copy(os.path.join(os.path.dirname(__file__), "app-terminal.js"), os.path.join(OUT, "assets", "app.js"))

# ---------- Google Реклама: тег и конверсии ----------
# id — тег аккаунта (AW-…), lead / wa / tg — метки конверсий «заявка с формы», «клик WhatsApp», «клик Telegram».
# Пока id пустой, тег на страницы не ставится. Согласие на cookie: Consent Mode v2, по умолчанию всё запрещено
# до нажатия «Принять» в баннере (выбор хранится в localStorage под ключом mv_consent).
GADS = {"id": "AW-18637206602", "lead": "XeeLCO7D484dEMro9LZF", "wa": "7MHfCPHD484dEMro9LZF", "tg": "dAlJCK-V7M4dEMro9LZF"}

def gads_tag():
    if not GADS["id"]:
        return ""
    cfg = json.dumps(GADS)
    return f'''<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
gtag("consent","default",{{ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",analytics_storage:"denied",wait_for_update:500}});
try{{if(localStorage.getItem("mv_consent")==="granted")gtag("consent","update",{{ad_storage:"granted",ad_user_data:"granted",ad_personalization:"granted",analytics_storage:"granted"}});}}catch(e){{}}
gtag("set","ads_data_redaction",true);gtag("set","url_passthrough",true);
gtag("js",new Date());gtag("config","{GADS["id"]}");window.MV_ADS={cfg};</script>
<script async src="https://www.googletagmanager.com/gtag/js?id={GADS["id"]}"></script>
'''

def write(name, s):
    open(os.path.join(OUT, name), "w", encoding="utf-8").write(s)

# ---------- данные ----------
US_VNZH = {
 "slug": "vnzh-ssha", "title": "ВНЖ США: виза L-1A → Грин-карта EB-1C | Maxis Visa",
 "desc": "Переезд в США через открытие филиала действующей компании: виза L-1A для всей семьи, затем Грин-карта EB-1C. Сопровождение под ключ — $50 000.",
 "price": "$50 000",
 "conditions": [
   ("building", "Действующий бизнес", "Компания за пределами США, которая продолжает работать после вашего переезда."),
   ("briefcase", "Руководящий опыт", "Вы работаете в этой компании на руководящей должности не меньше 1 года за последние 3 года."),
   ("map", "Офис в США", "Открытие дочерней компании или филиала в США, аренда реального офиса и стартовый капитал."),
 ],
 "stages": [
   ("1–2 мес.", "Подготовка", "Регистрация компании в США, получение EIN, открытие счёта, аренда офиса."),
   ("1–1,5 мес.", "Досье", "Пятилетний бизнес-план и подготовка петиции адвокатом."),
   ("1–3 мес.", "Виза L-1A", "Подача в USCIS — ускоренное рассмотрение 15 рабочих дней, собеседование и переезд. Первая виза выдаётся на 1 год."),
   ("через 12 мес.", "Грин-карта EB-1C", "После года работы офиса — продление L-1A и подача на Грин-карту EB-1C. Супруг получает право на работу, дети — бесплатные школы."),
 ],
 "includes": ["Аудит бизнеса", "Регистрация компании в США и помощь со счётом и офисом", "Пятилетний бизнес-план для USCIS",
              "Полное сопровождение лицензированного иммиграционного адвоката: виза L-1A для всей семьи, продление и подача на Грин-карту EB-1C",
              "Подготовка к интервью"],
 "excluded": ["Госпошлины USCIS", "Переводы", "Аренда офиса", "Оборотный капитал на счёте вашей компании"],
 "faq": [
   ("Нужно ли закрывать бизнес дома?", "Нет. Наоборот, это условие программы: компания за пределами США должна продолжать работу после вашего переезда."),
   ("Сколько действует первая виза L-1A?", "Первая виза для нового офиса выдаётся на 1 год. После года работы офиса её продлевают и подают на Грин-карту EB-1C."),
   ("Можно ли переехать всей семьёй?", "Да. Сопровождение включает визу L-1A для всей семьи. Супруг получает право на работу в США, дети ходят в бесплатные государственные школы."),
   ("Что не входит в стоимость $50 000?", "Госпошлины USCIS, переводы документов, аренда офиса и оборотный капитал на счёте вашей компании оплачиваются отдельно."),
 ],
}

SCHENGEN_DOCS = [
 "Загранпаспорт: действует минимум 3 месяца после выезда из Шенгена, 2 чистые страницы; старые паспорта с визами",
 "Анкета и цветное фото 35×45 мм не старше 6 месяцев",
 "Билеты или бронь туда и обратно, бронь жилья на весь период поездки",
 "Справка с работы с должностью и зарплатой, документы ИП, справка из учебного заведения или пенсионное",
 "Выписка со счёта с остатком на всю поездку",
 "Медицинская страховка с покрытием от 30 000 € на весь срок",
 "ВНЖ Сербии — если вы подаёте в Белграде и не являетесь гражданином Сербии",
]
D_FEE = {"de": "75 € (дети — 37,50 €)", "it": "116 € (студенты — 50 €)", "fr": "99 €", "pt": "110 €"}

GATES = [
 {"g": "A", "iata": "JFK", "city": "Нью-Йорк", "country": "США", "href": "vizy-ssha.html", "region": "us",
  "visas": "B1/B2, F-1, J-1, H-1B, L-1, O-1, E-2, K-1", "vnzh": "Виза L-1A → Грин-карта EB-1C", "price": "виза от 1 000 €"},
]
_G = {"de": ("B", "FRA", "Франкфурт"), "it": ("C", "FCO", "Рим"), "fr": ("D", "CDG", "Париж"), "pt": ("E", "LIS", "Лиссабон")}
_VN = {"de": "Работа, Голубая карта ЕС, Карта шансов, бизнес", "it": "Residenza Elettiva, бизнес, учёба, работа",
       "fr": "Passeport Talent на 4 года, Visiteur", "pt": "D7, D8 Digital Nomad, учёба, работа, Golden Visa"}
for c in COUNTRIES:
    g, iata, city = _G[c["region"]]
    c.update({"gate": g, "iata": iata, "city": city})
    GATES.append({"g": g, "iata": iata, "city": city, "country": c["name"], "href": c["slug"] + ".html", "region": c["region"],
                  "visas": "Шенгенская виза C, национальная виза D", "vnzh": _VN[c["region"]], "price": "ВНЖ " + c["from"]})
GATES.append({"g": "F", "iata": "LHR", "city": "Лондон", "country": "Великобритания", "href": "uk-turisticheskaya.html", "region": "uk",
              "visas": "Гостевая виза, рабочая виза Skilled Worker", "vnzh": "", "price": "по запросу"})
GATE_OF = {"us": GATES[0], "uk": GATES[-1]}
for g in GATES:
    GATE_OF[g["region"]] = g

U = "https://images.unsplash.com/{}?auto=format&fit=crop&w=1200&q=70"
PHOTOS = {
 "us": (U.format("photo-1503572327579-b5c6afe5c5c5"), "Статуя Свободы, Нью-Йорк", "#23395B"),
 "de": (U.format("photo-1560969184-10fe8719e047"), "Бранденбургские ворота, Берлин", "#2E2E2E"),
 "it": (U.format("photo-1552832230-c0197dd311b5"), "Колизей, Рим", "#B4442E"),
 "fr": (U.format("photo-1511739001486-6bfe10ce785f"), "Эйфелева башня, Париж", "#2B4C7E"),
 "pt": (U.format("photo-1585208798174-6cedd86e019a"), "Жёлтый трамвай, Лиссабон", "#1F6F5C"),
 "uk": (U.format("photo-1486299267070-83823f5448dd"), "Биг-Бен, Лондон", "#3A3F58"),
}
def photo(region, cls="photo", extra=""):
    url, alt, col = PHOTOS[region]
    return f'<figure class="{cls}" style="background:{col}"><img src="{url}" alt="{alt}" loading="lazy">{extra}</figure>'

VISAS = B.VISAS
UK = B.EXTRA
for v in VISAS: v["gate"], v["iata"], v["city"] = "A", "JFK", "Нью-Йорк"
for v in UK: v["gate"], v["iata"], v["city"] = "F", "LHR", "Лондон"

FLIGHTS = [  # главное табло: страна, услуга, тип, цена
 ("US", "США", "Туристическая виза B1/B2", "visa", "1 000 €", "viza-b1-b2.html"),
 ("US", "США", "ВНЖ: виза L-1A → Грин-карта EB-1C", "vnzh", "$50 000", "vnzh-ssha.html"),
 ("DE", "Германия", "ВНЖ: работа, Голубая карта ЕС", "vnzh", "от 3 000 €", "vnzh-germaniya.html"),
 ("IT", "Италия", "ВНЖ: Residenza Elettiva, бизнес", "vnzh", "от 5 000 €", "vnzh-italiya.html"),
 ("FR", "Франция", "ВНЖ: Passeport Talent на 4 года", "vnzh", "от 8 000 €", "vnzh-franciya.html"),
 ("PT", "Португалия", "ВНЖ: D7, D8 Digital Nomad", "vnzh", "от 5 600 €", "vnzh-portugaliya.html"),
 ("RS", "Сербия", "ВНЖ, виза талантов, ИП и DOO, счёт", "vnzh", "по запросу", "serbiya.html"),
 ("GB", "Великобритания", "Гостевая и рабочая виза", "visa", "по запросу", "uk-turisticheskaya.html"),
 ("EU", "Шенген", "Туристическая виза C", "visa", "по запросу", "evropa.html#vizy"),
]

ARRIVALS = [("SVO", "Москва"), ("LED", "Санкт-Петербург"), ("MSQ", "Минск"), ("ALA", "Алматы"), ("TAS", "Ташкент"),
            ("EVN", "Ереван"), ("TBS", "Тбилиси"), ("IST", "Стамбул")]

PATH = [
 ("send", "Регистрация", "Заявка", "Оставляете заявку на сайте или пишете в мессенджер. Отвечаем за 15 минут в рабочее время."),
 ("search", "Досмотр", "Оценка кейса", "Бесплатная консультация: цель, гражданство, статус в Сербии, шансы."),
 ("pen", "Посадочный талон", "Договор", "Фиксируем стоимость и состав работ в договоре с Maxis Group."),
 ("doc", "Паспортный контроль", "Документы", "Анкеты, справки, переводы, апостили — собираем и проверяем каждый лист."),
 ("calendar", "Посадка", "Подача", "Записываем в посольство, консульство или визовый центр и готовим к интервью."),
 ("plane", "Вылет", "Результат", "Паспорт с визой или карта резидента. Остаёмся на связи и после вылета."),
]

WHY = [
 ("map", "Офис в Белграде", "Подаём документы в посольства и консульства, которые работают в Белграде."),
 ("chat", "На вашем языке", "Консультируем на русском, сербском и английском. В посольстве США в Белграде интервью проходит в том числе на русском."),
 ("lock", "Цена в договоре", "Стоимость сопровождения фиксирована. Госпошлины показываем отдельно — вы платите их напрямую."),
 ("target", "Честная оценка", "Если шансы низкие, говорим об этом до оплаты и предлагаем другой маршрут."),
 ("doc", "Документы без ошибок", "Анкеты, справки и переводы проверяют два специалиста."),
 ("bell", "Менеджер на связи", "Личный менеджер в WhatsApp или Telegram сообщает о каждом этапе."),
]

ALL_FAQ = [
 ("Какие визы и ВНЖ вы оформляете?", "Визы в США всех основных категорий и ВНЖ США через визу L-1A и Грин-карту EB-1C; визы и ВНЖ в Германию, Италию, Францию и Португалию; визы в Великобританию."),
 ("Почему Белград?", "Наш офис в Белграде, и здесь работают посольства и консульства нужных стран. Иностранцы с сербским ВНЖ подают документы здесь — США требуют подавать в стране гражданства или проживания."),
 ("На каком языке собеседование в посольстве США в Белграде?", "Консульский отдел в Белграде проводит интервью на английском, сербском или русском языке."),
 ("Сколько стоит туристическая виза в США?", "Сопровождение визы B1/B2 — 1 000 € за человека. Консульский сбор ($185) оплачивается отдельно."),
 ("Сколько стоит ВНЖ?", "США через L-1A и EB-1C — $50 000; Германия — от 3 000 €; Италия — от 5 000 €; Португалия — от 5 600 €; Франция — от 8 000 €, Passeport Talent — 13 000 €. Госпошлины оплачиваются отдельно."),
 ("Сколько стоят шенгенские визы?", "Стоимость сопровождения шенгенских и национальных виз называем после консультации — она зависит от страны и цели поездки. Консульский сбор за визу C — 90 €."),
 ("Вы гарантируете результат?", "Решение принимает только консульство или миграционная служба. Мы отвечаем за качество подготовки: правильную программу, полный пакет документов и сопровождение на каждом этапе."),
]

# ---------- иконки мессенджеров ----------
WA, TG, VB = B.WA_SVG, B.TG_SVG, B.VB_SVG
PLANE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></svg>'
DEP_IC = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 20h20M3.5 13.5l3 1.2L18 10c1.5-.6 3 .2 3 1s-1 1.4-2.2 1.9L8 17.5 2.8 15z"/></svg>'
ARR_IC = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 20h20M4 9l2.8 1.3 5.4 4.9 7.1 2.3c1.2.4 2.4-.2 2.6-1s-.6-1.5-1.8-1.9L10 11.5 8.5 4.8 6.3 4z"/></svg>'

# ---------- шаблон ----------
def flap(code):
    return '<span class="flap" aria-hidden="true">' + "".join(f"<i>{ch}</i>" for ch in code) + "</span>"

def nav_us():
    out = f'<a href="vnzh-ssha.html"><span class="gate-chip">ВНЖ</span><div><b>ВНЖ США: L-1A → EB-1C</b><span class="s">Переезд через филиал вашей компании</span></div></a>'
    out += "".join(f'<a href="{v["slug"]}.html"><span class="gate-chip">{v["code"]}</span><div><b>{v["name"]}</b><span class="s">{v["short"]}</span></div></a>' for v in VISAS)
    return out

def nav_eu():
    out = "".join(f'<a href="{c["slug"]}.html"><span class="gate-chip">{c["flag"]}</span><div><b>{c["name"]}: визы и ВНЖ</b><span class="s">{c["short"]}</span></div></a>' for c in COUNTRIES)
    out += "".join(f'<a href="{v["slug"]}.html"><span class="gate-chip">UK</span><div><b>{v["name"]}</b><span class="s">{v["short"]}</span></div></a>' for v in UK)
    out += '<a href="evropa.html"><span class="gate-chip">EU</span><div><b>Все страны Европы</b><span class="s">Сравнение стран и шенгенские визы</span></div></a>'
    return out

CHEV = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'

def head(title, desc, active=""):
    def a(href, label, key):
        return f'<a href="{href}"{" class=\"active\"" if key == active else ""}>{label}</a>'
    mob = ('<a href="index.html">Главная</a><a href="vizy-ssha.html">США: визы и ВНЖ</a><div class="sub"><a href="vnzh-ssha.html">ВНЖ США: L-1A → EB-1C</a>'
           + "".join(f'<a href="{v["slug"]}.html">{v["name"]}</a>' for v in VISAS) + '</div><a href="evropa.html">Европа: визы и ВНЖ</a><div class="sub">'
           + "".join(f'<a href="{c["slug"]}.html">{c["name"]}: визы и ВНЖ</a>' for c in COUNTRIES)
           + "".join(f'<a href="{v["slug"]}.html">{v["name"]}</a>' for v in UK) + '</div><a href="serbiya.html">Сербия: ВНЖ, бизнес, банк</a><div class="sub">'
           + "".join(f'<a href="{x[3]}">{x[1]}</a>' for x in GP.SERBIA) + '<a href="https://maxisgroup-serbia.com/" target="_blank" rel="noopener">Недвижимость в Белграде</a></div><a href="ceny.html">Цены</a><a href="o-kompanii.html">О компании</a><a href="index.html#otzyvy">Отзывы</a><a href="blog.html">Блог</a><a href="kontakty.html">Контакты</a><a href="#form" class="btn btn-primary">Бесплатная консультация</a>')
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{gads_tag()}<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Onest:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%3E%3Crect width='40' height='40' rx='9' fill='%230E1116'/%3E%3Ctext x='20' y='26' text-anchor='middle' font-family='monospace' font-weight='700' font-size='15' fill='%23FFC93C'%3EMV%3C/text%3E%3C/svg%3E">
</head>
<body data-wa="{C['wa']}">
<div class="strip"><div class="container">
 <div class="l"><span>ВИЗОВЫЙ ЦЕНТР · БЕЛГРАД</span><span>{C['hours']}</span></div>
 <div class="r"><span>Белград <b class="clock js-clock">--:--</b></span><a href="tel:{C['phone2_href']}">{C['phone2']}</a>
 <div class="msg"><a href="https://t.me/{C['tg']}" aria-label="Telegram">{TG}</a><a href="https://wa.me/{C['wa']}" aria-label="WhatsApp">{WA}</a><a href="viber://chat?number=%2B{C['wa']}" aria-label="Viber">{VB}</a></div></div>
</div></div>
<header class="site"><div class="container">
 <a class="logo" href="index.html"><span class="logo-mark">MV</span><span>MAXIS VISA<small>Визовый центр · Белград</small></span></a>
 <nav class="main" aria-label="Основное меню">
  <div class="dd"><button type="button">США {CHEV}</button><div class="dd-menu">{nav_us()}</div></div>
  <div class="dd"><button type="button">Европа {CHEV}</button><div class="dd-menu">{nav_eu()}</div></div>
  <div class="dd"><button type="button"{" class=\"active\"" if active == "serbiya" else ""}>Сербия {CHEV}</button><div class="dd-menu">{GP.nav_serbia()}</div></div>
  {a("ceny.html", "Цены", "ceny")}{a("o-kompanii.html", "О компании", "about")}{a("index.html#otzyvy", "Отзывы", "otzyvy")}{a("blog.html", "Блог", "blog")}{a("kontakty.html", "Контакты", "kontakty")}
 </nav>
 <a href="#form" class="btn btn-primary btn-sm header-cta">Бесплатная консультация</a>
 <button class="burger" type="button" aria-label="Меню"><span></span><span></span><span></span></button>
</div></header>
<div class="mobile-nav">{mob}</div>
<main>
'''

def foot():
    return f'''</main>
<footer class="site"><div class="container">
 <div class="foot-sign"><span>MAXIS VISA</span> ВИЗОВЫЙ ЦЕНТР В БЕЛГРАДЕ · ВИЗЫ И ВНЖ В США И ЕВРОПУ</div>
 <div class="cols">
  <div><a class="logo" href="index.html" style="color:#fff"><span class="logo-mark">MV</span><span>MAXIS VISA<small style="color:#8B93A1">Визовый центр · Белград</small></span></a>
   <p style="margin-top:16px">Визовое направление {C['company']}. Визы и ВНЖ в США, Германию, Италию, Францию и Португалию, визы в Великобританию, ВНЖ и бизнес в Сербии.</p></div>
  <div><h4>США</h4><a href="vnzh-ssha.html">ВНЖ: L-1A → EB-1C</a>{"".join(f'<a href="{v["slug"]}.html">Виза {v["code"]}</a>' for v in VISAS)}<a href="test-viza-ssha.html">Тест на шансы</a></div>
  <div><h4>Европа</h4>{"".join(f'<a href="{c["slug"]}.html">{c["name"]}</a>' for c in COUNTRIES)}{"".join(f'<a href="{v["slug"]}.html">{v["name"]}</a>' for v in UK)}<a href="evropa.html">Все страны</a></div>
  <div><h4>Сербия</h4>{"".join(f'<a href="{x[3]}">{x[1]}</a>' for x in GP.SERBIA)}<a href="serbiya.html">Все услуги в Сербии</a></div>
  <div><h4>Контакты</h4><a href="tel:{C['phone2_href']}">{C['phone2']}</a><a href="tel:{C['phone_href']}">{C['phone']}</a><a href="mailto:{C['email']}">{C['email']}</a><a href="https://t.me/{C['tg']}">Telegram @{C['tg']}</a><a href="ceny.html">Цены</a><a href="faq.html">Вопросы и ответы</a><a href="garantii.html">Гарантии</a><a href="o-kompanii.html">О компании</a><a href="blog.html">Блог</a></div>
 </div>
 <div class="fb"><span>© 2026 Maxis Visa · {C['company']}</span><span><a href="politika.html">Политика конфиденциальности</a><a href="politika.html#cookie">Cookie</a></span></div>
 <p class="disclaimer">Maxis Visa — частная консалтинговая компания, не связанная с государственными органами. Мы не являемся представителем посольств, консульств, визовых центров и миграционных служб. Решение о выдаче визы или вида на жительство принимает только уполномоченный государственный орган. Государственные сборы оплачиваются заявителем отдельно. Мы берём плату только за свои услуги, а подать документы самостоятельно можно на официальных сайтах: <a href="https://travel.state.gov/content/travel/en/us-visas.html" target="_blank" rel="noopener">визы США</a>, <a href="https://home-affairs.ec.europa.eu/policies/schengen/schengen-visas_en" target="_blank" rel="noopener">шенгенские визы</a>, <a href="https://www.gov.uk/browse/visas-immigration" target="_blank" rel="noopener">визы Великобритании</a>, <a href="https://www.mup.gov.rs/" target="_blank" rel="noopener">МВД Сербии</a>, <a href="https://www.apr.gov.rs/" target="_blank" rel="noopener">регистрация компаний в Сербии (APR)</a>.</p>
</div></footer>
<div class="modal" id="thanks" role="dialog" aria-modal="true" aria-labelledby="thanks-h"><div class="modal-box"><span class="tick">ЗАЯВКА ПРИНЯТА</span><h3 id="thanks-h">Спасибо за заявку!</h3><p>Менеджер свяжется с вами в течение 15 минут в рабочее время.</p><button class="btn btn-dark" type="button" data-close>Хорошо</button></div></div>
<div class="cookie"><p>Мы используем cookie, чтобы сайт работал, а с вашего согласия — для рекламы и статистики Google. <a href="politika.html#cookie">Подробнее</a></p><div class="cookie-btns"><button class="btn btn-sm cookie-no" type="button" data-consent="denied">Отклонить</button><button class="btn btn-primary btn-sm" type="button" data-consent="granted">Принять</button></div></div>
<div class="float"><a class="f-tg" href="https://t.me/{C['tg']}" aria-label="Telegram">{TG}</a><a class="f-wa" href="https://wa.me/{C['wa']}" aria-label="WhatsApp">{WA}</a></div>
<script src="assets/app.js"></script>
</body></html>'''

def options(selected=""):
    o = ['<option value="">Какая виза или ВНЖ нужны?</option>', f'<option{" selected" if selected=="vnzh-us" else ""}>ВНЖ США: L-1A → Грин-карта EB-1C</option>']
    o += [f'<option{" selected" if selected==v["code"] else ""}>Виза США {v["code"]}</option>' for v in VISAS]
    for c in COUNTRIES:
        o.append(f'<option{" selected" if selected==c["region"] else ""}>{c["name"]}: ВНЖ</option>')
        o.append(f'<option>{c["name"]}: виза</option>')
    o += [f'<option{" selected" if selected==v["code"] else ""}>{v["name"]}</option>' for v in UK]
    o += [f'<option{" selected" if selected==x[6] else ""}>{x[6]}</option>' for x in GP.SERBIA]
    o.append("<option>Не знаю, нужна консультация</option>")
    return "".join(o)

def form(selected="", title="Заявка на консультацию", fid=""):
    idattr = f' id="{fid}"' if fid else ""
    return f'''<form class="form lead-form"{idattr} style="position:relative"><h3>{title}</h3>
<label>Имя<input name="name" autocomplete="name" maxlength="120" required></label>
<input type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">
<label>Телефон, WhatsApp или Telegram<input name="phone" type="tel" autocomplete="tel" maxlength="60" required></label>
<label>Направление<select name="visa">{options(selected)}</select></label>
<label class="consent"><input type="checkbox" required checked><span>Согласен на обработку персональных данных по <a href="politika.html">политике конфиденциальности</a></span></label>
<button class="btn btn-primary" type="submit">Получить консультацию</button></form>'''

def counter(selected=""):
    return f'''<section class="section" id="form"><div class="container"><div class="counter">
<div><span class="sign"><b>✓</b>Бесплатная консультация</span><h2>Подберём визу или ВНЖ за 15 минут</h2><p>Расскажите, в какую страну и зачем едете, — назовём подходящую визу или программу ВНЖ, сроки и стоимость. Консультация бесплатная.</p>
<div class="alt"><a href="https://wa.me/{C['wa']}">{WA}WhatsApp</a><a href="https://t.me/{C['tg']}">{TG}Telegram</a><a href="tel:{C['phone2_href']}">{C['phone2']}</a></div></div>
{form(selected)}</div></div></section>'''

def sign(letter, text, icon=None):
    inner = ic(icon) if icon else ""
    return f'<span class="sign"><b>{letter}</b>{text}</span>' if not icon else f'<span class="sign"><b>{inner}</b>{text}</span>'

def board(rows, title="НАПРАВЛЕНИЯ И ЦЕНЫ"):
    r = "".join(f'''<a class="b-row" href="{href}">{flap(code)}<span class="b-dest"><b>{dest}</b><span>{what}</span></span><span class="b-type {"t-visa" if t=="visa" else "t-vnzh"}">{"ВИЗА" if t=="visa" else "ВНЖ"}</span><span class="b-price">{price}</span></a>'''
                for code, dest, what, t, price, href in rows)
    return f'''<div class="board" role="region" aria-label="Направления и цены">
<div class="board-top"><span class="board-title">{DEP_IC}{title}</span><span class="board-time">Белград <b class="js-clock">--:--</b></span></div>
<div class="b-row b-head"><span>СТРАНА</span><span>УСЛУГА</span><span class="b-type" style="color:#6B7280;font-weight:500;background:none">ТИП</span><span style="text-align:right">ЦЕНА</span></div>
{r}
<div class="board-foot"><span><span class="blink" style="color:#8BE9C8">●</span> Приём заявок открыт</span><span>Цена — сопровождение под ключ, без госпошлин</span></div></div>'''

def hero(crumb, signhtml, h1, lead, right, ctas=None, facts=None, single=False):
    ctas = ctas or '<a href="#form" class="btn btn-primary">Бесплатная консультация</a>'
    fh = ""
    if facts:
        fh = '<div class="hero-facts">' + "".join(f'<div class="hf"><small>{s}</small><b>{b}</b></div>' for _, s, b in facts) + "</div>"
    cr = f'<div class="crumbs"><a href="index.html">Главная</a> / {crumb}</div>' if crumb else ""
    return f'''<section class="hero{" single" if single else ""}"><div class="container"><div>{cr}{signhtml}<h1>{h1}</h1><p class="lead">{lead}</p>{fh}<div class="ctas">{ctas}</div></div>{right}</div></section>'''

def boarding_pass(href, iata, city, title, cls, gate, flight, price, note="сопровождение"):
    tag = "a" if href else "div"
    hr = f' href="{href}"' if href else ""
    return f'''<{tag} class="pass"{hr}><div class="pass-main">
<div class="pass-head"><span class="air">MAXIS VISA</span><span>{"ВИД НА ЖИТЕЛЬСТВО" if cls=="ВНЖ" else "ВИЗА"}</span></div>
<div class="pass-route"><b>BEG</b><span class="pl">{PLANE}</span><b>{iata}</b></div>
<div class="pass-city"><span>Белград</span><span>{city}</span></div>
<h3>{title}</h3>
<div class="pass-fields"><div><small>Услуга</small><b>{cls}</b></div><div><small>Страна</small><b>{gate}</b></div><div><small>Срок</small><b>{flight}</b></div></div></div>
<div class="pass-stub"><div><small>{note.upper()}</small><div class="pp">{price}</div></div><div class="barcode" aria-hidden="true"></div></div></{tag}>'''

def gates_grid(items=None):
    items = items or GATES
    out = []
    for g in items:
        vn = f'<div class="gl"><span class="tg t-vnzh">ВНЖ</span><span>{g["vnzh"]}</span></div>' if g["vnzh"] else ""
        out.append(f'''<a class="gate" href="{g["href"]}">{photo(g["region"], "photo card-photo")}
<div class="gate-body"><h3>{g["country"]}</h3><div class="gl"><span class="tg t-visa">ВИЗЫ</span><span>{g["visas"]}</span></div>{vn}
<div class="gate-price"><b>{g["price"]}</b><span class="go">Подробнее →</span></div></div></a>''')
    return '<div class="gates">' + "".join(out) + "</div>"

def path_html():
    return '<div class="path">' + "".join(f'<div class="pstep"><span class="no">0{i+1}</span><div class="pic">{ic(icon)}</div><h3>{t}</h3><p>{d}</p></div>' for i, (icon, zone, t, d) in enumerate(PATH)) + "</div>"

def path_section():
    return f'''<section class="section dark"><div class="container"><div class="sec-head">{sign("→", "Как мы работаем")}<h2>Как мы оформляем визу или ВНЖ</h2><p class="lead">Шесть шагов от заявки до паспорта с визой или карты резидента. На каждом шаге с вами личный менеджер.</p></div>{path_html()}</div></section>'''

def cards(items, cls="g3"):
    return f'<div class="grid {cls}">' + "".join(f'<div class="card"><div class="ico">{ic(i)}</div><h3>{t}</h3><p>{d}</p></div>' for i, t, d in items) + "</div>"

def checks(items, x=False):
    return f'<ul class="checks{" x" if x else ""}">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"

def faq(items):
    return '<div class="faq">' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items) + "</div>"

def table(rows, head):
    return ('<div class="table-wrap"><table><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f'<td{" class=\"p w\"" if j == len(r)-1 and j > 0 else ""}>{x}</td>' for j, x in enumerate(r)) + "</tr>" for r in rows) + "</tbody></table></div>")

def tariffs(pk):
    out = []
    for i, (t, price, note, inc) in enumerate(pk):
        out.append(f'''<div class="tariff{" main" if i == 0 else ""}"><span class="cls">{"Основной тариф" if i == 0 else "Тариф"}</span><h3>{t}</h3><div class="pr">{price}</div><small>{note}</small>{checks(inc)}<a href="#form" class="btn {"btn-primary" if i == 0 else "btn-ghost"}">Оставить заявку</a></div>''')
    return f'<div class="tariffs n{min(len(pk),3)}">' + "".join(out) + "</div>"

def crew():
    return f'''<section class="section white"><div class="container crew">
<div class="badge"><img src="assets/igor-azarov.jpg" alt="Игорь Азаров, главный менеджер Maxis Visa"><div class="badge-row"><div><small>ГЛАВНЫЙ МЕНЕДЖЕР</small><b>Игорь Азаров</b></div><span class="bc" aria-hidden="true"></span></div></div>
<div>{sign("★", "Главный менеджер")}<h2>Игорь Азаров</h2><p class="lead">Главный менеджер Maxis Visa и визового направления Maxis Group в Белграде.</p>
<blockquote>«Мы берём на себя всю бумажную работу и честно говорим о шансах ещё до оплаты.»</blockquote>
<div class="ctas"><a href="#form" class="btn btn-primary">Записаться на консультацию</a><a href="o-kompanii.html" class="btn btn-ghost">О компании</a></div></div></div></section>'''

GUIDES = list(B.POSTS)                    # общие статьи о визах
ARTICLES = A.ARTICLES                     # статьи к страницам услуг (поле "service")
B.POSTS = GUIDES + ARTICLES
ART_BY_SERVICE = {a["service"]: a for a in ARTICLES}
BLOG_GROUPS = [("Общее о визах", lambda p: p in GUIDES), ("США", lambda p: p.get("tag") in ("США", "ВНЖ")),
               ("Великобритания", lambda p: p.get("tag") == "Великобритания"),
               ("Европа", lambda p: p.get("tag") in ("Германия", "Италия", "Франция", "Португалия")),
               ("Сербия", lambda p: p.get("tag") == "Сербия")]

def post_href(p):
    return f'{p["service"]}.html#statya' if p.get("service") else f'{p["slug"]}.html'

def posts(items=None):
    items = GUIDES[:3] if items is None else items
    return '<div class="grid g3">' + "".join(f'''<a class="post" href="{post_href(p)}"><div class="post-top"><b>{p["label"]}</b><span>{p["tag"].upper()}</span></div><div class="post-body"><small>{p["tag"]}</small><h3>{p["title"]}</h3><p>{p["excerpt"]}</p><span class="more">Читать →</span></div></a>''' for p in items) + "</div>"

def related(p, n=3):
    """Другие статьи: сначала той же группы, затем общие."""
    grp = next((f for _, f in BLOG_GROUPS if f(p)), None)
    same = [x for x in B.POSTS if x is not p and grp and grp(x)]
    rest = [x for x in GUIDES if x is not p and x not in same]
    return (same + rest)[:n]

def article_cta(a):
    """Блок на странице услуги со ссылкой на статью."""
    return (f'<section class="section white"><div class="container"><div class="sec-head">{sign("✎", "Статья")}<h2>Подробно об этой услуге</h2>'
            f'<p class="lead">Требования, документы, сроки, госпошлины и частые причины отказа — по официальным источникам.</p></div>'
            f'{posts([a])}</div></section>')

def note(text, icon="info", first=False):
    return f'<div class="note{" first" if first else ""}">{ic(icon)}<span>{text}</span></div>'

# ---------- страницы ----------
def build_index():
    b = head("Maxis Visa — визы и ВНЖ в США и Европу из Белграда", "Терминал BEG: визы и ВНЖ в США, Германию, Италию, Францию и Португалию, визы в Великобританию. Виза в США B1/B2 — 1 000 €, ВНЖ США через L-1A и EB-1C — $50 000.")
    b += hero("", sign("BEG", "Терминал Белград · вылеты"), "Ваш вылет в США и Европу начинается <em>в Белграде</em>",
              "Maxis Visa — это терминал, где граждане разных стран оформляют визы и вид на жительство. Подбираем маршрут, готовим документы и ведём до паспорта с визой или карты резидента.",
              board(FLIGHTS), '<a href="#form" class="btn btn-primary">Зарегистрироваться на консультацию</a><a href="#gates" class="btn btn-ghost">Все гейты</a>')
    b += f'''<div class="arrivals"><div class="container"><span class="arr-label">{ARR_IC}ПРИЛЁТЫ · К НАМ ПРИЛЕТАЮТ ИЗ</span><div class="arr-list">{"".join(f"<span><i>{a}</i>{c}</span>" for a, c in ARRIVALS)}</div></div></div>
<section class="section" id="gates"><div class="container"><div class="sec-head">{sign("A–F", "Гейты")}<h2>Выберите гейт: визы и ВНЖ</h2><p class="lead">В каждой стране — виза для поездки и вид на жительство для переезда.</p></div>{gates_grid()}</div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign("★", "Популярные рейсы")}<h2>Посадочные талоны с фиксированной ценой</h2></div>
<div class="passes">{boarding_pass("viza-b1-b2.html", "JFK", "Нью-Йорк", "Туристическая виза в США B1/B2", "Виза", "A", "MV101", "1 000 €", "за человека")}
{boarding_pass("vnzh-ssha.html", "JFK", "Нью-Йорк", "ВНЖ США: L-1A → Грин-карта EB-1C", "ВНЖ", "A", "MV105", "$50 000", "под ключ")}
{boarding_pass("vnzh-franciya.html", "CDG", "Париж", "ВНЖ Франции Passeport Talent на 4 года", "ВНЖ", "D", "MV401", "13 000 €", "под ключ")}</div></div></section>
{path_section()}
<section class="section"><div class="container"><div class="sec-head">{sign("i", "Почему Maxis Visa")}<h2>Сервис терминала</h2></div>{cards(WHY)}</div></section>
{crew()}
<section class="section"><div class="container"><div class="sec-head">{sign("?", "Справочная")}<h2>Частые вопросы</h2></div>{faq(ALL_FAQ)}<div style="margin-top:24px"><a href="faq.html" class="btn btn-ghost">Все вопросы</a></div></div></section>
<section class="section white"><div class="container"><div class="sec-head row"><div>{sign("✎", "Блог")}<h2>Полезное перед вылетом</h2></div><a href="blog.html" class="btn btn-ghost">Все статьи</a></div>{posts()}</div></section>
{counter()}'''
    write("index.html", b + foot())

def us_rows():
    rows = [("JFK", "MV105", "ВНЖ США", "L-1A → Грин-карта EB-1C", "A", "vnzh", "$50 000", "vnzh-ssha.html")]
    for i, v in enumerate(VISAS):
        rows.append(("JFK", f"MV1{i+1:02d}" if i == 0 else f"MV1{i+11:02d}", "Виза " + v["code"], v["name"], "A", "visa", v["price"], v["slug"] + ".html"))
    return rows

def build_us_hub():
    b = head("Визы и ВНЖ в США из Белграда — гейт A | Maxis Visa", "Все визы в США: B1/B2 за 1 000 €, F-1, J-1, H-1B, L-1, O-1, E-2, K-1. ВНЖ США через визу L-1A и Грин-карту EB-1C — $50 000.")
    b += hero("Гейт A · США", sign("A", "Гейт A · BEG → JFK"), "Визы и ВНЖ <em>в США</em>",
              "Подаём в посольство США в Белграде — интервью можно пройти на русском. Для переезда — виза L-1A с переходом на Грин-карту EB-1C.",
              board(us_rows(), "ГЕЙТ A · США"))
    b += f'''<section class="section white"><div class="container"><div class="sec-head">{sign("A", "ВНЖ США")}<h2>Переезд в США через филиал вашей компании</h2><p class="lead">Виза L-1A для всей семьи, через год — Грин-карта EB-1C. Сопровождение лицензированного иммиграционного адвоката.</p></div>
<div class="passes" style="grid-template-columns:minmax(0,1fr)">{boarding_pass("vnzh-ssha.html", "JFK", "Нью-Йорк", "ВНЖ США: L-1A → Грин-карта EB-1C", "ВНЖ", "A", "MV105", "$50 000", "под ключ")}</div></div></section>
<section class="section"><div class="container"><div class="sec-head">{sign("A", "Визы США")}<h2>Все визы в США</h2></div>
<div class="passes">{"".join(boarding_pass(v["slug"]+".html", "JFK", "Нью-Йорк", v["name"], v["code"], "A", "MV1" + str(10+i), v["price"], v.get("price_note","")) for i, v in enumerate(VISAS))}</div></div></section>
{path_section()}{counter()}'''
    write("vizy-ssha.html", b + foot())

def build_visa(v, region):
    g = GATE_OF[region]
    is_tour = v["slug"] == "viza-b1-b2"
    pnote = "за человека" if is_tour else "после консультации"
    b = head(f'{v["name"]} — оформление из Белграда | Maxis Visa', f'{v["name"]}: требования, документы, сроки и стоимость. {v["short"]}')
    crumb = f'<a href="{"vizy-ssha.html" if region=="us" else "evropa.html"}">Гейт {g["g"]} · {g["country"]}</a> / {v["code"]}'
    b += hero(crumb, sign(g["g"], f'Гейт {g["g"]} · BEG → {g["iata"]}'), v["h1"], v["lead"],
              f'<div>{boarding_pass("", g["iata"], g["city"], v["name"], v["code"], g["g"], "MV" + ("101" if is_tour else "1" + str(len(v["code"]))), v["price"], pnote)}</div>',
              '<a href="#form" class="btn btn-primary">Получить консультацию</a><a href="#price" class="btn btn-ghost">Стоимость</a>', v["facts"])
    if region == "us":
        fee_rows = [("Сопровождение Maxis Visa", v["price"] + (" за человека" if is_tour else "")), ("Консульский сбор (MRV)", v["fee"]),
                    ("Visa Integrity Fee — при введении взимания", "$250"), ("Фото, переводы, справки", "по факту")]
        wedo = B.WE_DO
    else:
        fee_rows = [("Сопровождение Maxis Visa", v["price"])] + [(a, bb) for a, bb, _ in v["fees"]]
        wedo = B.WE_DO_EU
    b += f'''<section class="section white"><div class="container split">
<div>{sign("✓", "Кому подходит")}<h2>Цели поездки</h2>{checks(v["who"])}</div>
<div>{sign("×", "Не подходит")}<h2>Когда нужна другая виза</h2>{checks(v["not"], True)}{note('Не уверены, какая виза нужна? Подберём на <a href="#form">бесплатной консультации</a>.')}</div></div></section>
<section class="section"><div class="container split">
<div>{sign("!", "Требования")}<h2>Требования к пассажиру</h2>{checks(v["req"])}</div>
<div>{sign("▣", "Ручная кладь")}<h2>Документы</h2>{checks(v["docs"])}{note("Точный список зависит от вашей ситуации — персональный чек-лист составим после консультации.")}</div></div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign("i", "Сервис")}<h2>Что мы делаем по визе {v["code"]}</h2></div>{cards(wedo)}</div></section>
<section class="section" id="price"><div class="container"><div class="sec-head">{sign("€", "Тариф")}<h2>Стоимость визы {v["code"]}</h2></div>
{table(fee_rows, ("Статья", "Сумма"))}<p class="fine">Госпошлины — по данным на декабрь 2026 года, могут меняться. Актуальные суммы проверяем перед оплатой.</p></div></section>
{path_section()}
{crew()}
<section class="section"><div class="container"><div class="sec-head">{sign("?", "Справочная")}<h2>Вопросы о визе {v["code"]}</h2></div>{faq(v["faq"])}</div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign(g["g"], "Другие рейсы")}<h2>Смотрите также</h2></div>{board(us_rows() if region=="us" else FLIGHTS, "ГЕЙТ A · США" if region=="us" else "ВЫЛЕТЫ")}</div></section>
{counter(v["code"])}'''
    write(v["slug"] + ".html", b + foot())

def build_us_vnzh():
    d = US_VNZH
    b = head(d["title"], d["desc"])
    b += hero('<a href="vizy-ssha.html">Гейт A · США</a> / ВНЖ', sign("A", "Гейт A · BEG → JFK · ВНЖ"), "ВНЖ США: виза L-1A → <em>Грин-карта EB-1C</em>",
              "Переезд в США через открытие филиала действующей компании. Виза L-1A для всей семьи, а через год работы офиса — подача на Грин-карту.",
              f'<div>{boarding_pass("", "JFK", "Нью-Йорк", "ВНЖ США: L-1A → Грин-карта EB-1C", "ВНЖ", "A", "MV105", d["price"], "под ключ")}</div>',
              '<a href="#form" class="btn btn-primary">Обсудить переезд</a><a href="#price" class="btn btn-ghost">Стоимость</a>',
              [("", "Первая виза L-1A", "на 1 год"), ("", "Ускоренное рассмотрение", "15 рабочих дней в USCIS"), ("", "Семья", "супругу — право на работу"), ("", "Сопровождение", "$50 000 под ключ")])
    b += f'''<section class="section white"><div class="container"><div class="sec-head">{sign("!", "Условия посадки")}<h2>Основные условия</h2></div>{cards(d["conditions"])}</div></section>
<section class="section"><div class="container"><div class="sec-head">{sign("⏱", "Время в пути")}<h2>Этапы и сроки</h2></div>
<div class="tl">{"".join(f'<div class="tl-item"><span class="t">{t}</span><div><b>{h}</b><p>{p}</p></div></div>' for t, h, p in d["stages"])}</div></div></section>
<section class="section white" id="price"><div class="container"><div class="sec-head">{sign("€", "Тариф")}<h2>Стоимость сопровождения</h2></div>
<div class="split" style="align-items:stretch">{tariffs([("L-1A → Грин-карта EB-1C под ключ", d["price"], "за основного заявителя с семьёй", d["includes"])])}
<div class="card"><h3>Оплачивается отдельно</h3>{checks(d["excluded"], True)}<p class="fine" style="margin-top:18px">Госпошлины USCIS, переводы, аренда офиса и оборотный капитал на счёте вашей компании в стоимость не входят.</p></div></div></div></section>
{path_section()}{crew()}
<section class="section"><div class="container"><div class="sec-head">{sign("?", "Справочная")}<h2>Вопросы о ВНЖ США</h2></div>{faq(d["faq"])}</div></section>
{counter("vnzh-us")}'''
    write("vnzh-ssha.html", b + foot())

def build_country(c):
    g = GATE_OF[c["region"]]
    b = head(c["title"].replace("ВНЖ ", "Визы и ВНЖ ", 1) if not c["title"].startswith("ВНЖ Франции") else c["title"], c["desc"])
    rows = [(c["iata"], f'MV{ "BCDE".index(c["gate"])+2 }0{i+1}', "ВНЖ " + c["of"], t, c["gate"], "vnzh", price, "#price") for i, (t, price, _, _) in enumerate(c["packages"])]
    rows += [(c["iata"], f'MV{ "BCDE".index(c["gate"])+2 }08', "Виза " + c["in"], "Шенгенская виза C", c["gate"], "visa", "по запросу", "#vizy"),
             (c["iata"], f'MV{ "BCDE".index(c["gate"])+2 }09', "Виза " + c["in"], "Национальная виза D", c["gate"], "visa", "по запросу", "#vizy")]
    b += hero(f'<a href="evropa.html">Европа</a> / Гейт {c["gate"]} · {c["name"]}', sign(c["gate"], f'Гейт {c["gate"]} · BEG → {c["iata"]}'),
              f'Визы и ВНЖ <em>{c["in"]}</em>', c["lead"], board(rows, f'ГЕЙТ {c["gate"]} · {c["name"].upper()}'),
              '<a href="#form" class="btn btn-primary">Получить консультацию</a><a href="#price" class="btn btn-ghost">Стоимость ВНЖ</a><a href="#vizy" class="btn btn-ghost">Визы</a>', c["facts"])
    b += f'<section class="section white"><div class="container">{note("<b>Как проходит оформление ВНЖ.</b> " + c["how"], first=True)}</div></section>'
    if c.get("advantages"):
        b += f'<section class="section"><div class="container"><div class="sec-head">{sign("★", "Passeport Talent")}<h2>Преимущества программы</h2></div>{cards(c["advantages"])}</div></section>'
    if c.get("tracks_compare"):
        t = c["tracks_compare"]
        b += f'''<section class="section white"><div class="container"><div class="sec-head">{sign("D", "Три рейса")}<h2>Треки Passeport Talent</h2><p class="lead">Выбираем трек на аудите — по опыту, проекту и бюджету.</p></div>
{table([[f"<b>{r[0]}</b>"] + list(r[1:]) for r in t["rows"]], ["Критерий"] + t["cols"]).replace(' class="p w"', '')}</div></section>'''
    if c["programs"]:
        b += f'''<section class="section"><div class="container"><div class="sec-head">{sign(c["gate"], "Рейсы ВНЖ")}<h2>Программы ВНЖ {c["of"]}</h2><p class="lead">Подберём основание под цель переезда, доход и состав семьи.</p></div>
<div class="grid g3">{"".join(f'<div class="card"><div class="ico">{ic(i)}</div><span class="code">{code}</span><h3>{t}</h3><p>{d}</p></div>' for i, t, code, d in c["programs"])}</div></div></section>'''
    tl = '<div class="tl">' + "".join(f'<div class="tl-item"><span class="t">{"0"+str(i+1)}</span><div><b>{a}</b><p>{bb}</p></div></div>' for i, (a, bb) in enumerate(c["timeline"])) + "</div>"
    right = (f'<div>{sign("▣", "Этап 2" if c["region"]=="de" else "Программа")}<h2>{c["stage2_title"]}</h2>{checks(c["stage2"])}</div>' if c["stage2"]
             else f'<div>{sign("⏱", "Время в пути")}<h2>Сроки</h2>{tl}</div>')
    b += f'''<section class="section white"><div class="container split"><div>{sign("▣", "Ручная кладь")}<h2>{c["stage1_title"]}</h2>{checks(c["stage1"])}{note("Точный список зависит от программы — персональный чек-лист составим после консультации.")}</div>{right}</div></section>'''
    if c["stage2"]:
        b += f'<section class="section"><div class="container"><div class="sec-head">{sign("⏱", "Время в пути")}<h2>Сроки</h2></div>{tl}</div></section>'
    extras = f'<h3 style="margin:40px 0 14px">Дополнительные услуги</h3>{table(c["extras"], ("Услуга", "Стоимость"))}' if c.get("extras") else ""
    b += f'''<section class="section{"" if c["stage2"] else ""}" id="price" style="background:#fff"><div class="container"><div class="sec-head">{sign("€", "Тарифы ВНЖ")}<h2>Стоимость ВНЖ {c["of"]}</h2><p class="lead">Цена сопровождения фиксируется в договоре. Госпошлины оплачиваются отдельно.</p></div>
{tariffs(c["packages"])}{extras}<h3 style="margin:40px 0 14px">Госпошлины и финансовые требования</h3>{table(c["fees"], ("Статья", "Сумма"))}
<p class="fine">Сборы — по данным на декабрь 2026 года и могут меняться. Актуальные суммы проверяем перед подачей.</p></div></section>
<section class="section" id="vizy"><div class="container"><div class="sec-head">{sign(c["gate"], "Рейсы · визы")}<h2>Визы {c["in"]}</h2><p class="lead">Шенгенская виза C — для поездок до 90 дней в любые 180 дней. Национальная виза D — для работы, учёбы и первого этапа ВНЖ. Граждане Сербии ездят в Шенген без визы.</p></div>
<div class="split"><div>{tariffs([("Шенгенская виза C", "по запросу", "туризм, гости, бизнес", ["Выбор консульства и визового центра", "Анкета и проверка документов", "Брони и страховка", "Запись на подачу в Белграде"]), ("Национальная виза D", "по запросу", "работа, учёба, первый этап ВНЖ", ["Подбор основания", "Пакет документов и переводы", "Запись в консульство", "Сопровождение до визы"])]).replace("tariffs n2", "tariffs n1")}</div>
<div><h3 style="margin-bottom:14px">Документы на шенгенскую визу</h3>{checks(SCHENGEN_DOCS)}
<h3 style="margin:28px 0 14px">Сборы</h3>{table([("Консульский сбор, виза C", "90 € (дети 6–11 лет — 45 €, до 6 лет — бесплатно)"), ("Консульский сбор, виза D", D_FEE[c["region"]]), ("Сервисный сбор визового центра", "по тарифу центра")], ("Статья", "Сумма"))}
<p class="fine">Срок рассмотрения визы C — обычно до 15 календарных дней, в сезон дольше.</p></div></div></div></section>
{crew()}
<section class="section"><div class="container"><div class="sec-head">{sign("?", "Справочная")}<h2>Вопросы о визах и ВНЖ {c["of"]}</h2></div>{faq(c["faq"])}</div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign("A–F", "Другие гейты")}<h2>Смотрите также</h2></div>{gates_grid([x for x in GATES if x["region"] != c["region"]][:3])}</div></section>
{counter(c["region"])}'''
    write(c["slug"] + ".html", b + foot())

def build_eu_hub():
    b = head("Визы и ВНЖ в Европу: Германия, Италия, Франция, Португалия, Великобритания | Maxis Visa",
             "Гейты B–F: визы и ВНЖ в Германию, Италию, Францию и Португалию, визы в Великобританию. Сравнение программ, сроков и стоимости.")
    rows = [r for r in FLIGHTS if r[4] not in ("A",)]
    b += hero("Европа", sign("B–F", "Гейты B–F · Европа"), "Визы и ВНЖ <em>в Европу</em>",
              "Вид на жительство и национальные визы D в Германию, Италию, Францию и Португалию, шенгенские визы и визы в Великобританию.", board(rows, "ГЕЙТЫ B–F · ЕВРОПА"))
    cmp = [(f'<a href="{c["slug"]}.html"><b>Гейт {c["gate"]} · {c["name"]}</b></a>', c["short"], c["term"], c["from"]) for c in COUNTRIES]
    b += f'''<section class="section"><div class="container"><div class="sec-head">{sign("B–F", "Гейты")}<h2>Страны</h2></div>{gates_grid(GATES[1:])}</div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign("≡", "Сравнение")}<h2>ВНЖ: страны в одной таблице</h2></div>{table(cmp, ("Страна", "Программы", "Сроки", "Сопровождение"))}</div></section>
<section class="section" id="vizy"><div class="container"><div class="sec-head">{sign("C", "Шенген")}<h2>Шенгенские визы</h2><p class="lead">Туристическая виза C — до 90 дней в любые 180 дней по всем странам Шенгена. Подаём в консульство страны основного пребывания. Граждане Сербии ездят без визы.</p></div>
<div class="split"><div>{tariffs([("Шенгенская виза C", "по запросу", "туризм, гости, бизнес", ["Выбор консульства по маршруту", "Анкета и проверка документов", "Брони и страховка", "Запись на подачу в Белграде"])])}</div><div>{checks(SCHENGEN_DOCS)}</div></div></div></section>
{path_section()}{counter()}'''
    write("evropa.html", b + foot())

def build_prices():
    b = head("Цены — визы и ВНЖ в США и Европу | Maxis Visa", "Тарифы Maxis Visa: виза в США B1/B2 — 1 000 €, ВНЖ США — $50 000, ВНЖ Германии от 3 000 €, Италии от 5 000 €, Португалии от 5 600 €, Франции от 8 000 €.", "ceny")
    b += hero("Цены", sign("€", "Тарифы"), "Тарифы <em>терминала</em>", "Цена сопровождения фиксируется в договоре. Госпошлины показываем отдельно — вы платите их напрямую.", "", single=True)
    us = [("<b>ВНЖ США: L-1A → Грин-карта EB-1C</b>", "Под ключ, с иммиграционным адвокатом", "$50 000")]
    us += [(f'<a href="{v["slug"]}.html"><b>Виза {v["code"]}</b></a>', v["short"], v["price"] + (" за человека" if v["slug"] == "viza-b1-b2" else "")) for v in VISAS]
    eu = []
    for c in COUNTRIES:
        for t, price, n, _ in c["packages"]:
            eu.append((f'<a href="{c["slug"]}.html"><b>Гейт {c["gate"]} · {c["name"]}</b></a>', t, price))
        for t, price in c.get("extras", []):
            eu.append((c["name"], t, price))
        eu.append((c["name"], "Шенгенская виза C, национальная виза D", "по запросу"))
    uk = [(f'<a href="{v["slug"]}.html"><b>{v["name"]}</b></a>', v["short"], v["price"]) for v in UK]
    b += f'''<section class="section white"><div class="container"><div class="sec-head">{sign("A", "Гейт A · США")}<h2>США</h2></div>{table(us, ("Услуга", "Что это", "Стоимость"))}</div></section>
<section class="section"><div class="container"><div class="sec-head">{sign("B–E", "Гейты B–E · ЕС")}<h2>Германия, Италия, Франция, Португалия</h2></div>{table(eu, ("Страна", "Услуга", "Стоимость"))}</div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign("F", "Гейт F")}<h2>Великобритания</h2></div>{table(uk + [("<b>Консультация</b>", "Подбор визы или программы, оценка шансов", "бесплатно")], ("Услуга", "Что это", "Стоимость"))}
<p class="fine">Госпошлины для каждой страны — на её странице.</p></div></section>
<section class="section"><div class="container"><div class="sec-head">{sign("RS", "Сербия")}<h2>Сербия</h2></div>{table([(f'<a href="{x[3]}"><b>{x[1]}</b></a>', x[2], "по запросу") for x in GP.SERBIA], ("Услуга", "Что это", "Стоимость"))}
<p class="fine">Цену называем после бесплатной консультации и фиксируем в договоре. Госпошлины и сборы APR оплачиваются отдельно.</p></div></section>{counter()}'''
    write("ceny.html", b + foot())

def build_about():
    b = head("О компании Maxis Visa — терминал BEG в Белграде", "Maxis Visa — визовое направление Maxis Group d.o.o. Beograd. Главный менеджер — Игорь Азаров.", "about")
    b += hero("О компании", sign("BEG", "О терминале"), "Maxis Visa — <em>терминал</em> в Белграде",
              f"Визовое направление {C['company']}. Помогаем гражданам разных стран получить визы и вид на жительство в США и Европе.", "", single=True)
    b += f'''<section class="section white"><div class="container"><div class="stats">
<div class="stat"><b>6</b><span>гейтов: США, Германия, Италия, Франция, Португалия, Великобритания</span></div><div class="stat"><b>3</b><span>языка: русский, сербский, английский</span></div><div class="stat"><b>15 мин</b><span>время ответа на заявку</span></div><div class="stat"><b>0 €</b><span>стоит первая консультация</span></div></div></div></section>
{crew()}{RV.section(sign, "about")}
<section class="section"><div class="container"><div class="sec-head">{sign("i", "Сервис")}<h2>Почему выбирают нас</h2></div>{cards(WHY)}</div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign("M", "Maxis Group")}<h2>Другие услуги группы</h2></div>
{link_cards(GROUP_SERVICES)}</div></section>
{counter()}'''
    write("o-kompanii.html", b + foot())

def build_guarantees():
    b = head("Гарантии Maxis Visa", "Наши обязательства: фиксированная цена, бесплатная консультация, честная оценка шансов, конфиденциальность.")
    b += hero("Гарантии", sign("✓", "Гарантии"), "Наши <em>гарантии</em>", "Отвечаем за то, что зависит от нас: программу, документы, сроки и прозрачность цены.", "", single=True)
    b += f'''<section class="section white"><div class="container">{cards(B.GUARANTEES)}</div></section>
<section class="section"><div class="container split"><div>{sign("✓", "Наша зона")}<h2>За что мы отвечаем</h2>{checks(["Правильный выбор визы или программы ВНЖ", "Полный и логичный пакет документов", "Своевременная запись на подачу", "Подготовка к интервью", "Информирование на каждом этапе"])}</div>
<div>{sign("×", "Вне нашего контроля")}<h2>На что мы не влияем</h2>{checks(["Решение консульства или миграционной службы", "Очереди на подачу и собеседование", "Дополнительные проверки", "Изменение правил и сборов"], True)}{note("Компания, которая «гарантирует визу», вводит в заблуждение: решение принимает только государственный орган.")}</div></div></section>{counter()}'''
    write("garantii.html", b + foot())

def build_faq_page():
    allq = ALL_FAQ + US_VNZH["faq"] + [q for c in COUNTRIES for q in c["faq"]] + [q for v in VISAS + UK for q in v["faq"]]
    b = head("Вопросы и ответы о визах и ВНЖ | Maxis Visa", "Ответы на частые вопросы о визах и ВНЖ в США, Германии, Италии, Франции, Португалии и визах в Великобританию.")
    b += hero("Справочная", sign("?", "Вопросы"), "Вопросы <em>и ответы</em>", "Не нашли ответ — спросите на бесплатной консультации.", "", single=True)
    b += f'<section class="section white"><div class="container">{faq(allq)}</div></section>{counter()}'
    write("faq.html", b + foot())

def build_blog():
    b = head("Блог Maxis Visa — полезное о визах и ВНЖ", "Статьи о визах и ВНЖ: США, Великобритания, Германия, Италия, Франция, Португалия и Сербия — требования, документы, сроки и сборы.", "blog")
    b += hero("Блог", sign("✎", "Блог"), "Полезное <em>о визах и ВНЖ</em>", "Правила, документы и сроки по каждой нашей услуге — простым языком и по официальным источникам.", "", single=True)
    for i, (name, f) in enumerate(BLOG_GROUPS):
        items = [p for p in B.POSTS if f(p)]
        if items:
            b += f'<section class="section{" white" if i % 2 else ""}"><div class="container"><div class="sec-head"><h2>{name}</h2></div>{posts(items)}</div></section>'
    b += counter()
    write("blog.html", b + foot())
    for p in GUIDES:
        a = head(f'{p["title"]} | Maxis Visa', p["excerpt"], "blog")
        url = f'https://maxis-visa.com/{p["slug"]}.html'
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "Article", "headline": p["title"], "description": p["excerpt"], "inLanguage": "ru", "dateModified": "2026-12-16",
             "mainEntityOfPage": url, "author": {"@type": "Organization", "name": "Maxis Visa", "url": "https://maxis-visa.com/"},
             "publisher": {"@type": "Organization", "name": "Maxis Visa", "url": "https://maxis-visa.com/"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Главная", "item": "https://maxis-visa.com/"},
                {"@type": "ListItem", "position": 2, "name": "Блог", "item": "https://maxis-visa.com/blog.html"},
                {"@type": "ListItem", "position": 3, "name": p["title"], "item": url}]}]}
        a = a.replace("</head>", '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n</head>", 1)
        a += hero('<a href="blog.html">Блог</a>', sign("✎", p["tag"]), p["title"], p["excerpt"], "", single=True)
        svc = ""
        if p.get("service"):
            svc = note(f'<b>{p["service_name"]}.</b> Цены, состав услуги и бесплатная консультация — на странице <a href="{p["service"]}.html">{p["service_name"]}</a>.', "info", True)
        a += f'''<section class="section white"><div class="container"><article class="article">{svc}{p["body"]}{note("Информация актуальна на декабрь 2026 года. Правила меняются — уточняйте детали на консультации.")}</article></div></section>
<section class="section"><div class="container"><div class="sec-head"><h2>Другие статьи</h2></div>{posts(related(p))}</div></section>{counter()}'''
        write(p["slug"] + ".html", a + foot())

STEM = lambda w: w[:5]
def _words(t):
    return {STEM(w) for w in re.findall(r"[a-zа-яё0-9]+", re.sub(r"<[^>]+>", " ", t).lower()) if len(w) >= 4}

# карточка на странице услуги → раздел статьи (начало заголовка h2); остальные карточки ведут к началу статьи
CARD_TARGETS = {
 "bankovskie-scheta": {"Для физических лиц": "Какие бывают", "Для компаний": "Счёт для компании", "Для нерезидентов": "Счёт для нерезидента", "Документы": "Что проверяет", "Проверка банка": "Что проверяет", "Сопровождение": "Как помогает"},
 "biznes-serbiya": {"DOO (ООО)": "DOO или", "ИП (предузетник)": "DOO или", "Юридический адрес": "Регистрация в APR", "Счёт для бизнеса": "Счёт компании", "ВНЖ основателя": "Бизнес и ВНЖ", "Бухгалтерия": "DOO или"},
 "vnzh-serbiya": {"Через работу": "Единое разрешение", "Воссоединение семьи": "Основные основания", "ПМЖ через 3 года": "ПМЖ"},
 "vnzh-nedvizhimost-serbiya": {"Собственность как основание": "Основание", "Без минимальной суммы": "Какая недвижимость", "Подтверждение права": "Документы", "ВНЖ до 3 лет": "Сроки", "ПМЖ через 3 года": "Путь к ПМЖ"},
 "viza-talantov-serbiya": {"Особая категория": "Что это", "Признанный диплом": "Признание диплома", "Первый ВНЖ на 1 год": "Сроки", "Работа": "Работа", "Общие документы": "Документы", "Подача": "Подача"},
 "yuridicheskiy-adres-serbiya": {"Адрес седишта": "Что такое", "Согласие собственника": "Что нужно", "Офис не обязателен": "Что такое", "Официальная почта": "Почта и проверки", "Проверки налоговой": "Почта и проверки"},
 "vnzh-franciya": {"Сразу на 4 года": "Passeport Talent", "Переезд всей семьёй": "Passeport Talent", "Право на работу": "Passeport Talent"},
 "vnzh-germaniya": {"*": "Основные основания"},
 "vnzh-italiya": {"*": "Основные основания"},
 "vnzh-portugaliya": {"Финансово независимые": "D7", "Цифровые кочевники": "D8"},
 "vnzh-ssha": {"Действующий бизнес": "Кому подходит", "Руководящий опыт": "Кому подходит", "Офис в США": "Этап 1"},
}

def embed_articles():
    """Статья — прямо на странице услуги (раздел #statya). Карточки на странице ведут к нужному разделу статьи.
    Старые адреса статей перенаправляются на страницы услуг (site/_redirects)."""
    redirects = []
    for a in ARTICLES:
        f = os.path.join(OUT, a["service"] + ".html")
        h = open(f, encoding="utf-8").read()
        # разделы статьи с якорями
        heads = []
        def anchor(m):
            heads.append(m.group(1)); return f'<h2 id="statya-{len(heads)}">{m.group(1)}</h2>'
        body = re.sub(r"<h2>(.*?)</h2>", anchor, a["body"])
        toc = '<div class="toc">' + "".join(f'<a href="#statya-{i+1}">{t}</a>' for i, t in enumerate(heads)) + "</div>"
        sec = (f'<section class="section white" id="statya"><div class="container"><div class="sec-head">{sign("✎", "Подробно")}'
               f'<h2>{a["title"]}</h2><p class="lead">{a["excerpt"]}</p></div>{toc}<article class="article">{body}'
               f'{note("Информация актуальна на декабрь 2026 года. Правила меняются — уточняйте детали на бесплатной консультации.")}</article></div></section>')
        # вставка: после первого раздела, который идёт за первым экраном
        i = h.index("</section>", h.index('<section class="hero')) + len("</section>")
        j = h.index("</section>", i) + len("</section>")
        h = h[:j] + sec + h[j:]
        # карточки содержания (не «Что мы делаем», не «Другие услуги», не цены) ведут к разделу статьи
        def link_cards_in(seg):
            def repl(m):
                inner = m.group(1); title = re.search(r"<h3>(.*?)</h3>", inner).group(1)
                tmap = CARD_TARGETS.get(a["service"], {})
                pref = tmap.get(title, tmap.get("*"))
                k = next((n for n, t in enumerate(heads) if pref and t.startswith(pref)), None)
                tgt = f"#statya-{k+1}" if k is not None else "#statya"
                return f'<a class="card card-link" href="{tgt}">{inner}<span class="more">Подробнее в статье ↓</span></a>'
            return re.sub(r'<div class="card">((?:(?!<div class="card">|class="more"|class="tariff).)*?<h3>.*?</h3>(?:<p>.*?</p>)?)</div>', repl, seg, flags=re.S)
        parts = re.split(r'(<section class="section[^"]*"[^>]*>)', h)
        for k in range(2, len(parts), 2):
            seg = parts[k]
            if 'class="card"' in seg and "statya" not in parts[k-1] and not re.search(r"<h2>(Что мы делаем|Другие услуги|Стоимость|Сколько стоит)", seg):
                parts[k] = link_cards_in(seg)
        h = "".join(parts)
        url = f'https://maxis-visa.com/{a["service"]}.html'
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["excerpt"], "inLanguage": "ru",
              "dateModified": "2026-12-16", "mainEntityOfPage": url, "url": url + "#statya",
              "author": {"@type": "Organization", "name": "Maxis Visa", "url": "https://maxis-visa.com/"},
              "publisher": {"@type": "Organization", "name": "Maxis Visa", "url": "https://maxis-visa.com/"}}
        h = h.replace("</head>", '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n</head>", 1)
        open(f, "w", encoding="utf-8").write(h)
        for old in (f'/{a["slug"]}.html', f'/{a["slug"]}'):
            redirects.append(f'{old} /{a["service"]} 301')
    open(os.path.join(OUT, "_redirects"), "w").write("\n".join(redirects) + "\n")

def build_contacts():
    b = head("Контакты Maxis Visa — Белград", "Телефон, мессенджеры и адрес Maxis Visa в Белграде.", "kontakty")
    b += hero("Контакты", sign("i", "Справочная"), "Справочная <em>терминала</em>", "Отвечаем в мессенджерах и по телефону. Консультация — онлайн или в офисе в Белграде.", f'<div>{form(fid="form")}</div>')
    b += f'''<section class="section white"><div class="container split"><div class="card">
<div class="ci"><div class="ico">{ic("phone")}</div><div><b><a href="tel:{C['phone2_href']}" style="text-decoration:none">{C['phone2']}</a></b><span>Мобильный телефон в Сербии</span></div></div>
<div class="ci"><div class="ico">{ic("phone")}</div><div><b><a href="tel:{C['phone_href']}" style="text-decoration:none">{C['phone']}</a></b><span>Телефон, WhatsApp, Viber</span></div></div>
<div class="ci"><div class="ico">{ic("send")}</div><div><b><a href="https://t.me/{C['tg']}" style="text-decoration:none">@{C['tg']}</a></b><span>Telegram</span></div></div>
<div class="ci"><div class="ico">{ic("mail")}</div><div><b><a href="mailto:{C['email']}" style="text-decoration:none">{C['email']}</a></b><span>Почта</span></div></div>
<div class="ci"><div class="ico">{ic("map")}</div><div><b>{C['address']}</b><span>Встреча в офисе — по записи</span></div></div>
<div class="ci"><div class="ico">{ic("clock")}</div><div><b>{C['hours']}</b><span>Заявки с сайта — круглосуточно</span></div></div></div>
<div><h2>Реквизиты</h2><p class="lead">{C['company']}<br>Республика Сербия.</p></div></div></section>'''
    write("kontakty.html", b + foot())

def build_policy():
    b = head("Политика конфиденциальности | Maxis Visa", "Политика обработки персональных данных и cookie на сайте maxis-visa.com.")
    b += f'''<section class="section white"><div class="container"><article class="article"><div class="crumbs"><a href="index.html">Главная</a> / Политика</div>
<h1 style="font-size:40px;margin-bottom:20px">Политика конфиденциальности</h1>
<p>Сайт maxis-visa.com принадлежит компании {C['company']}. Политика объясняет, какие данные мы собираем и как их используем.</p>
<h2>Какие данные мы получаем</h2><p>Имя, телефон, выбранное направление и комментарий, которые вы указываете в форме или сообщаете в мессенджерах.</p>
<h2>Зачем</h2><p>Только для связи, консультации и оказания услуг по оформлению виз и ВНЖ. Мы не продаём данные и не передаём их третьим лицам, кроме случаев, необходимых для оказания услуги по вашему поручению.</p>
<h2>Хранение</h2><p>Данные хранятся не дольше, чем нужно для оказания услуг и требований законодательства Республики Сербия.</p>
<h2>Ваши права</h2><p>Запросить доступ, исправление или удаление данных можно по адресу {C['email']}.</p>
<h2 id="cookie">Cookie</h2><p>Сайт использует cookie для работы и обезличенной статистики. Их можно отключить в настройках браузера.</p><p>Рекламные cookie Google (Google Реклама) сохраняются только после того, как вы нажмёте «Принять» в баннере о cookie. Они нужны, чтобы понимать, какая реклама приводит заявки. Без согласия Google получает только обезличенные сигналы без cookie.</p><p><button class="btn btn-sm btn-dark js-cookie-reset" type="button">Изменить выбор cookie</button></p></article></div></section>'''
    write("politika.html", b + foot())

def build_404():
    b = head("Рейс не найден | Maxis Visa", "Страница не найдена").replace('href="assets/', 'href="/assets/')
    b += hero("", sign("404", "Рейс не найден"), "Такого гейта <em>нет</em>", "Возможно, рейс перенесли. Вернитесь к табло вылетов.", board(FLIGHTS[:4]).replace('href="', 'href="/'), '<a href="/" class="btn btn-primary">К табло вылетов</a>')
    write("404.html", b + foot().replace('src="assets/', 'src="/assets/'))


# ================= v4: визовый центр, фото стран, без гейтов =================
def hero_photo(region, title, price, note, chips=()):
    ch = "".join(f'<span>{c}</span>' for c in chips)
    return f'''<div class="hero-photo">{photo(region, "photo big-photo")}
<div class="hp-card"><small>{note}</small><b>{title}</b><div class="hp-price">{price}</div><div class="hp-chips">{ch}</div></div></div>'''

def us_rows():
    rows = [("US", "ВНЖ США", "Виза L-1A → Грин-карта EB-1C", "vnzh", "$50 000", "vnzh-ssha.html")]
    rows += [("US", "Виза " + v["code"], v["name"], "visa", v["price"], v["slug"] + ".html") for v in VISAS]
    return rows

TERMS_US = {"viza-b1-b2": "до 10 лет"}

def build_index():
    b = head("Maxis Visa — визовый центр в Белграде: визы и ВНЖ в США и Европу", "Визовый центр в Белграде: визы и ВНЖ в США, Германию, Италию, Францию и Португалию, визы в Великобританию. Виза в США B1/B2 — 1 000 €, ВНЖ США через L-1A и EB-1C — $50 000.")
    facts = [("Визы", "туристические, рабочие, учебные"), ("ВНЖ", "США и 4 страны ЕС"), ("Виза в США B1/B2", "1 000 € за человека"), ("Консультация", "бесплатно, на русском")]
    b += f'''<section class="hero banner"><div class="banner-bg"><img src="assets/hero-sheremetyevo.jpg" alt="Паспорт и посадочный талон на фоне аэропорта и Нью-Йорка" fetchpriority="high"></div>
<div class="container"><div class="banner-text">{sign("✓", "Визовый центр в Белграде")}<h1>Визы и ВНЖ <em>в США и Европу</em></h1>
<p class="lead">Оформляем туристические, рабочие и студенческие визы и вид на жительство в США, Германии, Италии, Франции и Португалии, а также визы в Великобританию. Подбираем программу, готовим документы и ведём до результата.</p>
<div class="hero-facts">{"".join(f'<div class="hf"><small>{a}</small><b>{bb}</b></div>' for a, bb in facts)}</div>
<div class="ctas"><a href="#form" class="btn btn-primary">Бесплатная консультация</a><a href="#ceny" class="btn btn-ghost">Направления и цены</a></div></div></div></section>
<section class="section white" id="ceny"><div class="container"><div class="sec-head">{sign("€", "Направления и цены")}<h2>Визы и ВНЖ: что оформляем и сколько стоит</h2><p class="lead">Цена — сопровождение под ключ. Госпошлины оплачиваются отдельно.</p></div>{board(FLIGHTS)}</div></section>
'''
    b += f'''<div class="arrivals"><div class="container"><span class="arr-label">{ic("check")}ОФОРМЛЯЕМ</span><div class="arr-list">{"".join(f"<span>{x}</span>" for x in ["Туристические визы", "Рабочие визы", "Студенческие визы", "Бизнес-визы", "Шенгенские визы", "Национальные визы D", "ВНЖ", "Грин-карта"])}</div></div></div>
<section class="section" id="strany"><div class="container"><div class="sec-head">{sign("6", "Страны")}<h2>Визы и ВНЖ по странам</h2><p class="lead">Выберите страну: для каждой оформляем и визу для поездки, и вид на жительство для переезда.</p></div>{gates_grid()}</div></section>
<section class="section white" id="serbiya"><div class="container"><div class="sec-head row"><div>{sign("RS", "Сербия")}<h2>Услуги в Сербии</h2><p class="lead">ВНЖ и ПМЖ, виза талантов, ВНЖ через недвижимость, ИП и DOO, юридический адрес и банковские счета.</p></div><a href="serbiya.html" class="btn btn-ghost">Все услуги в Сербии</a></div>{link_cards(GP.SERBIA)}</div></section>
<section class="section"><div class="container"><div class="sec-head">{sign("€", "Популярные услуги")}<h2>Визы и ВНЖ с фиксированной ценой</h2><p class="lead">Цена сопровождения под ключ. Госпошлины оплачиваются отдельно.</p></div>
<div class="passes">{boarding_pass("viza-b1-b2.html", "JFK", "Нью-Йорк", "Туристическая виза в США B1/B2", "Виза", "США", "до 10 лет", "1 000 €", "за человека")}
{boarding_pass("vnzh-ssha.html", "JFK", "Нью-Йорк", "ВНЖ США: виза L-1A → Грин-карта EB-1C", "ВНЖ", "США", "от 1 года", "$50 000", "под ключ")}
{boarding_pass("vnzh-franciya.html", "CDG", "Париж", "ВНЖ Франции Passeport Talent", "ВНЖ", "Франция", "4 года", "13 000 €", "под ключ")}</div></div></section>
{path_section()}
<section class="section"><div class="container"><div class="sec-head">{sign("i", "Почему мы")}<h2>Почему выбирают Maxis Visa</h2></div>{cards(WHY)}</div></section>
{crew()}{RV.section(sign, "index")}
<section class="section"><div class="container"><div class="sec-head">{sign("?", "Вопросы")}<h2>Частые вопросы</h2></div>{faq(ALL_FAQ)}<div style="margin-top:24px"><a href="faq.html" class="btn btn-ghost">Все вопросы</a></div></div></section>
<section class="section white"><div class="container"><div class="sec-head row"><div>{sign("✎", "Блог")}<h2>Полезное о визах</h2></div><a href="blog.html" class="btn btn-ghost">Все статьи</a></div>{posts()}</div></section>
{counter()}'''
    write("index.html", b + foot())

def build_us_hub():
    b = head("Визы и ВНЖ в США из Белграда | Maxis Visa", "Все визы в США: B1/B2 за 1 000 €, F-1, J-1, H-1B, L-1, O-1, E-2, K-1. ВНЖ США через визу L-1A и Грин-карту EB-1C — $50 000.")
    b += hero("США", sign("US", "США"), "Визы и ВНЖ <em>в США</em>",
              "Подаём в посольство США в Белграде — собеседование можно пройти на русском. Для переезда — виза L-1A с переходом на Грин-карту EB-1C.",
              hero_photo("us", "Виза в США B1/B2", "1 000 €", "Туристическая виза · за человека", ["ВНЖ США — $50 000", "8 видов виз"]))
    b += f'''<section class="section white"><div class="container"><div class="sec-head">{sign("US", "Все услуги")}<h2>Визы и ВНЖ США с ценами</h2></div>{board(us_rows(), "США · ВИЗЫ И ВНЖ")}</div></section>
<section class="section"><div class="container"><div class="sec-head">{sign("ВНЖ", "ВНЖ США")}<h2>Переезд в США через филиал вашей компании</h2><p class="lead">Виза L-1A для всей семьи, через год — Грин-карта EB-1C. Сопровождение лицензированного иммиграционного адвоката.</p></div>
<div class="passes" style="grid-template-columns:minmax(0,1fr)">{boarding_pass("vnzh-ssha.html", "JFK", "Нью-Йорк", "ВНЖ США: виза L-1A → Грин-карта EB-1C", "ВНЖ", "США", "от 1 года", "$50 000", "под ключ")}</div></div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign("US", "Визы США")}<h2>Все визы в США</h2></div>
<div class="passes">{"".join(boarding_pass(v["slug"]+".html", "JFK", "Нью-Йорк", v["name"], "Виза " + v["code"], "США", v["term"], v["price"], v.get("price_note","")) for v in VISAS)}</div></div></section>
{path_section()}{counter()}'''
    write("vizy-ssha.html", b + foot())

def build_visa(v, region):
    g = GATE_OF[region]
    is_tour = v["slug"] == "viza-b1-b2"
    pnote = "за человека" if is_tour else "стоимость после консультации"
    b = head(f'{v["name"]} — оформление из Белграда | Maxis Visa', f'{v["name"]}: требования, документы, сроки и стоимость. {v["short"]}')
    crumb = f'<a href="{"vizy-ssha.html" if region=="us" else "evropa.html"}">{g["country"]}</a> / {v["code"]}'
    b += hero(crumb, sign("US" if region=="us" else "UK", "Виза " + v["code"]), v["h1"], v["lead"],
              hero_photo(region, v["name"], v["price"], "Виза · " + pnote, ["Срок: " + v["term"], "Консультация бесплатно"]),
              '<a href="#form" class="btn btn-primary">Получить консультацию</a><a href="#price" class="btn btn-ghost">Стоимость</a>', v["facts"])
    if region == "us":
        fee_rows = [("Сопровождение Maxis Visa", v["price"] + (" за человека" if is_tour else "")), ("Консульский сбор (MRV)", v["fee"]),
                    ("Visa Integrity Fee — при введении взимания", "$250"), ("Фото, переводы, справки", "по факту")]
        wedo = B.WE_DO
    else:
        fee_rows = [("Сопровождение Maxis Visa", v["price"])] + [(a, bb) for a, bb, _ in v["fees"]]
        wedo = B.WE_DO_EU
    b += f'''<section class="section white"><div class="container split">
<div>{sign("✓", "Кому подходит")}<h2>Для каких целей</h2>{checks(v["who"])}</div>
<div>{sign("×", "Не подходит")}<h2>Когда нужна другая виза</h2>{checks(v["not"], True)}{note('Не уверены, какая виза нужна? Подберём на <a href="#form">бесплатной консультации</a>.')}</div></div></section>
<section class="section"><div class="container split">
<div>{sign("!", "Требования")}<h2>Требования к заявителю</h2>{checks(v["req"])}</div>
<div>{sign("▣", "Документы")}<h2>Что понадобится</h2>{checks(v["docs"])}{note("Точный список зависит от вашей ситуации — персональный чек-лист составим после консультации.")}</div></div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign("i", "Наша работа")}<h2>Что мы делаем по визе {v["code"]}</h2></div>{cards(wedo)}</div></section>
<section class="section" id="price"><div class="container"><div class="sec-head">{sign("€", "Стоимость")}<h2>Сколько стоит виза {v["code"]}</h2></div>
{table(fee_rows, ("Статья", "Сумма"))}<p class="fine">Госпошлины — по данным на декабрь 2026 года, могут меняться. Актуальные суммы проверяем перед оплатой.</p></div></section>
{path_section()}
{crew()}
<section class="section"><div class="container"><div class="sec-head">{sign("?", "Вопросы")}<h2>Вопросы о визе {v["code"]}</h2></div>{faq(v["faq"])}</div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign("→", "Другие услуги")}<h2>Смотрите также</h2></div>{board(us_rows() if region=="us" else FLIGHTS, "США · ВИЗЫ И ВНЖ" if region=="us" else "НАПРАВЛЕНИЯ И ЦЕНЫ")}</div></section>
{counter(v["code"])}'''
    write(v["slug"] + ".html", b + foot())

def build_us_vnzh():
    d = US_VNZH
    b = head(d["title"], d["desc"])
    b += hero('<a href="vizy-ssha.html">США</a> / ВНЖ', sign("US", "ВНЖ США"), "ВНЖ США: виза L-1A → <em>Грин-карта EB-1C</em>",
              "Переезд в США через открытие филиала действующей компании. Виза L-1A для всей семьи, а через год работы офиса — подача на Грин-карту.",
              hero_photo("us", "L-1A → Грин-карта EB-1C", d["price"], "ВНЖ · сопровождение под ключ", ["Виза L-1A на 1 год", "Вся семья"]),
              '<a href="#form" class="btn btn-primary">Обсудить переезд</a><a href="#price" class="btn btn-ghost">Стоимость</a>',
              [("", "Первая виза L-1A", "на 1 год"), ("", "Ускоренное рассмотрение", "15 рабочих дней в USCIS"), ("", "Семья", "супругу — право на работу"), ("", "Сопровождение", "$50 000 под ключ")])
    b += f'''<section class="section white"><div class="container"><div class="sec-head">{sign("!", "Условия")}<h2>Основные условия</h2></div>{cards(d["conditions"])}</div></section>
<section class="section"><div class="container"><div class="sec-head">{sign("⏱", "Сроки")}<h2>Этапы и сроки</h2></div>
<div class="tl">{"".join(f'<div class="tl-item"><span class="t">{t}</span><div><b>{h}</b><p>{p}</p></div></div>' for t, h, p in d["stages"])}</div></div></section>
<section class="section white" id="price"><div class="container"><div class="sec-head">{sign("€", "Стоимость")}<h2>Стоимость сопровождения</h2></div>
<div class="split" style="align-items:stretch">{tariffs([("L-1A → Грин-карта EB-1C под ключ", d["price"], "за основного заявителя с семьёй", d["includes"])])}
<div class="card"><h3>Оплачивается отдельно</h3>{checks(d["excluded"], True)}</div></div></div></section>
{path_section()}{crew()}
<section class="section"><div class="container"><div class="sec-head">{sign("?", "Вопросы")}<h2>Вопросы о ВНЖ США</h2></div>{faq(d["faq"])}</div></section>
{counter("vnzh-us")}'''
    write("vnzh-ssha.html", b + foot())

def build_country(c):
    r = c["region"]
    b = head(c["title"] if c["title"].startswith("ВНЖ Франции") else c["title"].replace("ВНЖ ", "Визы и ВНЖ ", 1), c["desc"])
    rows = [(c["flag"], "ВНЖ " + c["of"], t, "vnzh", price, "#price") for t, price, _, _ in c["packages"]]
    rows += [(c["flag"], "Виза " + c["in"], "Шенгенская виза C", "visa", "по запросу", "#vizy"), (c["flag"], "Виза " + c["in"], "Национальная виза D", "visa", "по запросу", "#vizy")]
    main = c["packages"][0]
    b += hero(f'<a href="evropa.html">Европа</a> / {c["name"]}', sign(c["flag"], c["name"]),
              f'Визы и ВНЖ <em>{c["in"]}</em>', c["lead"],
              hero_photo(r, main[0], main[1], "ВНЖ · " + main[2], ["Шенгенская виза C", "Национальная виза D"]),
              '<a href="#form" class="btn btn-primary">Получить консультацию</a><a href="#price" class="btn btn-ghost">Стоимость ВНЖ</a><a href="#vizy" class="btn btn-ghost">Визы</a>', c["facts"])
    b += f'<section class="section white"><div class="container"><div class="sec-head">{sign(c["flag"], "Все услуги")}<h2>Визы и ВНЖ {c["in"]}: цены</h2></div>{board(rows, c["name"].upper() + " · ВИЗЫ И ВНЖ")}{note("<b>Как проходит оформление ВНЖ.</b> " + c["how"])}</div></section>'
    if c.get("advantages"):
        b += f'<section class="section"><div class="container"><div class="sec-head">{sign("★", "Passeport Talent")}<h2>Преимущества программы</h2></div>{cards(c["advantages"])}</div></section>'
    if c.get("tracks_compare"):
        t = c["tracks_compare"]
        b += f'''<section class="section white"><div class="container"><div class="sec-head">{sign("3", "Программы")}<h2>Три варианта Passeport Talent</h2><p class="lead">Выбираем вариант на аудите — по опыту, проекту и бюджету.</p></div>
{table([[f"<b>{x[0]}</b>"] + list(x[1:]) for x in t["rows"]], ["Критерий"] + t["cols"]).replace(' class="p w"', '')}</div></section>'''
    if c["programs"]:
        b += f'''<section class="section"><div class="container"><div class="sec-head">{sign(c["flag"], "Программы ВНЖ")}<h2>Основания для ВНЖ {c["of"]}</h2><p class="lead">Подберём основание под цель переезда, доход и состав семьи.</p></div>
<div class="grid g3">{"".join(f'<div class="card"><div class="ico">{ic(i)}</div><span class="code">{code}</span><h3>{t}</h3><p>{d}</p></div>' for i, t, code, d in c["programs"])}</div></div></section>'''
    tl = '<div class="tl">' + "".join(f'<div class="tl-item"><span class="t">{"0"+str(i+1)}</span><div><b>{a}</b><p>{bb}</p></div></div>' for i, (a, bb) in enumerate(c["timeline"])) + "</div>"
    right = (f'<div>{sign("▣", "Этап 2" if r=="de" else "Программа")}<h2>{c["stage2_title"]}</h2>{checks(c["stage2"])}</div>' if c["stage2"]
             else f'<div>{sign("⏱", "Сроки")}<h2>Сколько времени занимает</h2>{tl}</div>')
    b += f'''<section class="section white"><div class="container split"><div>{sign("▣", "Документы")}<h2>{c["stage1_title"]}</h2>{checks(c["stage1"])}{note("Точный список зависит от программы — персональный чек-лист составим после консультации.")}</div>{right}</div></section>'''
    if c["stage2"]:
        b += f'<section class="section"><div class="container"><div class="sec-head">{sign("⏱", "Сроки")}<h2>Сколько времени занимает</h2></div>{tl}</div></section>'
    extras = f'<h3 style="margin:40px 0 14px">Дополнительные услуги</h3>{table(c["extras"], ("Услуга", "Стоимость"))}' if c.get("extras") else ""
    b += f'''<section class="section white" id="price"><div class="container"><div class="sec-head">{sign("€", "Стоимость ВНЖ")}<h2>Сколько стоит ВНЖ {c["of"]}</h2><p class="lead">Цена сопровождения фиксируется в договоре. Госпошлины оплачиваются отдельно.</p></div>
{tariffs(c["packages"])}{extras}<h3 style="margin:40px 0 14px">Госпошлины и финансовые требования</h3>{table(c["fees"], ("Статья", "Сумма"))}
<p class="fine">Сборы — по данным на декабрь 2026 года и могут меняться. Актуальные суммы проверяем перед подачей.</p></div></section>
<section class="section" id="vizy"><div class="container"><div class="sec-head">{sign(c["flag"], "Визы")}<h2>Визы {c["in"]}</h2><p class="lead">Шенгенская виза C — для поездок до 90 дней в любые 180 дней. Национальная виза D — для работы, учёбы и первого этапа ВНЖ. Граждане Сербии ездят в Шенген без визы.</p></div>
<div class="split"><div>{tariffs([("Шенгенская виза C", "по запросу", "туризм, гости, бизнес", ["Выбор консульства и визового центра", "Анкета и проверка документов", "Брони и страховка", "Запись на подачу в Белграде"]), ("Национальная виза D", "по запросу", "работа, учёба, первый этап ВНЖ", ["Подбор основания", "Пакет документов и переводы", "Запись в консульство", "Сопровождение до визы"])]).replace("tariffs n2", "tariffs n1")}</div>
<div><h3 style="margin-bottom:14px">Документы на шенгенскую визу</h3>{checks(SCHENGEN_DOCS)}
<h3 style="margin:28px 0 14px">Сборы</h3>{table([("Консульский сбор, виза C", "90 € (дети 6–11 лет — 45 €, до 6 лет — бесплатно)"), ("Консульский сбор, виза D", D_FEE[r]), ("Сервисный сбор визового центра", "по тарифу центра")], ("Статья", "Сумма"))}
<p class="fine">Срок рассмотрения визы C — обычно до 15 календарных дней, в сезон дольше.</p></div></div></div></section>
{crew()}
<section class="section"><div class="container"><div class="sec-head">{sign("?", "Вопросы")}<h2>Вопросы о визах и ВНЖ {c["of"]}</h2></div>{faq(c["faq"])}</div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign("→", "Другие страны")}<h2>Смотрите также</h2></div>{gates_grid([x for x in GATES if x["region"] != r][:3])}</div></section>
{counter(r)}'''
    write(c["slug"] + ".html", b + foot())

def build_eu_hub():
    b = head("Визы и ВНЖ в Европу: Германия, Италия, Франция, Португалия, Великобритания | Maxis Visa",
             "Визы и ВНЖ в Германию, Италию, Францию и Португалию, визы в Великобританию. Сравнение программ, сроков и стоимости.")
    rows = [x for x in FLIGHTS if x[0] != "US"]
    b += hero("Европа", sign("EU", "Европа"), "Визы и ВНЖ <em>в Европу</em>",
              "Вид на жительство и национальные визы D в Германию, Италию, Францию и Португалию, шенгенские визы и визы в Великобританию.", board(rows, "ЕВРОПА · ВИЗЫ И ВНЖ"))
    cmp = [(f'<a href="{c["slug"]}.html"><b>{c["name"]}</b></a>', c["short"], c["term"], c["from"]) for c in COUNTRIES]
    b += f'''<section class="section"><div class="container"><div class="sec-head">{sign("5", "Страны")}<h2>Выберите страну</h2></div>{gates_grid(GATES[1:])}</div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign("≡", "Сравнение")}<h2>ВНЖ: страны в одной таблице</h2></div>{table(cmp, ("Страна", "Программы", "Сроки", "Сопровождение"))}</div></section>
<section class="section" id="vizy"><div class="container"><div class="sec-head">{sign("C", "Шенген")}<h2>Шенгенские визы</h2><p class="lead">Туристическая виза C — до 90 дней в любые 180 дней по всем странам Шенгена. Подаём в консульство страны основного пребывания. Граждане Сербии ездят без визы.</p></div>
<div class="split"><div>{tariffs([("Шенгенская виза C", "по запросу", "туризм, гости, бизнес", ["Выбор консульства по маршруту", "Анкета и проверка документов", "Брони и страховка", "Запись на подачу в Белграде"])])}</div><div>{checks(SCHENGEN_DOCS)}</div></div></div></section>
{path_section()}{counter()}'''
    write("evropa.html", b + foot())

_bp = build_prices
def build_prices():
    _bp()
    p = os.path.join(OUT, "ceny.html"); h = open(p, encoding="utf-8").read()
    h = h.replace("Тарифы <em>терминала</em>", "Цены на визы <em>и ВНЖ</em>")
    for a, bb in [('sign("A", "Гейт A · США")', ''), ("Гейт A · США", "США"), ("Гейты B–E · ЕС", "Европа"), ("Гейт F", "Великобритания")]:
        h = h.replace(a, bb)
    h = re.sub(r"<b>Гейт [A-F] · ", "<b>", h)
    h = h.replace('<span class="sign"><b>B–E</b>', '<span class="sign"><b>EU</b>').replace('<span class="sign"><b>F</b>', '<span class="sign"><b>UK</b>').replace('<span class="sign"><b>A</b>', '<span class="sign"><b>US</b>')
    open(p, "w", encoding="utf-8").write(h)

_ba = build_about
def build_about():
    _ba()
    p = os.path.join(OUT, "o-kompanii.html"); h = open(p, encoding="utf-8").read()
    h = (h.replace("Maxis Visa — <em>терминал</em> в Белграде", "Maxis Visa — визовый центр <em>в Белграде</em>")
          .replace('<span class="sign"><b>BEG</b>О терминале</span>', '<span class="sign"><b>i</b>О компании</span>')
          .replace("гейтов: США, Германия, Италия, Франция, Португалия, Великобритания", "стран: США, Германия, Италия, Франция, Португалия, Великобритания")
          .replace("О компании Maxis Visa — терминал BEG в Белграде", "О компании Maxis Visa — визовый центр в Белграде"))
    open(p, "w", encoding="utf-8").write(h)

def build_contacts():
    b = head("Контакты Maxis Visa — визовый центр в Белграде", "Телефон, мессенджеры и адрес визового центра Maxis Visa в Белграде.", "kontakty")
    b += hero("Контакты", sign("i", "Контакты"), "Контакты <em>визового центра</em>", "Отвечаем в мессенджерах и по телефону. Консультация — онлайн или в офисе в Белграде.", f'<div>{form(fid="form")}</div>')
    b += f'''<section class="section white"><div class="container split"><div class="card">
<div class="ci"><div class="ico">{ic("phone")}</div><div><b><a href="tel:{C['phone2_href']}" style="text-decoration:none">{C['phone2']}</a></b><span>Мобильный телефон в Сербии</span></div></div>
<div class="ci"><div class="ico">{ic("phone")}</div><div><b><a href="tel:{C['phone_href']}" style="text-decoration:none">{C['phone']}</a></b><span>Телефон, WhatsApp, Viber</span></div></div>
<div class="ci"><div class="ico">{ic("send")}</div><div><b><a href="https://t.me/{C['tg']}" style="text-decoration:none">@{C['tg']}</a></b><span>Telegram</span></div></div>
<div class="ci"><div class="ico">{ic("mail")}</div><div><b><a href="mailto:{C['email']}" style="text-decoration:none">{C['email']}</a></b><span>Почта</span></div></div>
<div class="ci"><div class="ico">{ic("map")}</div><div><b>{C['address']}</b><span>Встреча в офисе — по записи</span></div></div>
<div class="ci"><div class="ico">{ic("clock")}</div><div><b>{C['hours']}</b><span>Заявки с сайта — круглосуточно</span></div></div></div>
<div><h2>Реквизиты</h2><p class="lead">{C['company']}<br>Республика Сербия.</p></div></div></section>'''
    write("kontakty.html", b + foot())

def build_404():
    b = head("Страница не найдена | Maxis Visa", "Страница не найдена").replace('href="assets/', 'href="/assets/')
    b += hero("", sign("404", "Страница не найдена"), "Такой страницы <em>нет</em>", "Возможно, она переехала. Выберите страну или услугу.", board(FLIGHTS[:5]).replace('href="', 'href="/'), '<a href="/" class="btn btn-primary">На главную</a>')
    write("404.html", b + foot().replace('src="assets/', 'src="/assets/'))


def finalize(domain="https://maxis-visa.com"):
    pages = sorted(f for f in os.listdir(OUT) if f.endswith(".html") and f != "404.html")
    for f in pages:
        p = os.path.join(OUT, f); h = open(p, encoding="utf-8").read()
        url = domain + "/" + ("" if f == "index.html" else f)
        t = re.search(r"<title>(.*?)</title>", h).group(1); d = re.search(r'<meta name="description" content="(.*?)">', h).group(1)
        tags = (f'<link rel="canonical" href="{url}">\n<meta property="og:type" content="website">\n<meta property="og:url" content="{url}">\n'
                f'<meta property="og:title" content="{t}">\n<meta property="og:description" content="{d}">\n<meta property="og:image" content="{domain}/assets/igor-azarov.jpg">\n<meta property="og:locale" content="ru_RU">\n')
        if f == "index.html":
            tags += ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"ProfessionalService","name":"Maxis Visa","url":"' + domain +
                     '","description":"Визы и ВНЖ в США и Европу","address":{"@type":"PostalAddress","addressLocality":"Beograd","addressCountry":"RS"},"employee":{"@type":"Person","name":"Игорь Азаров","jobTitle":"Главный менеджер"},"parentOrganization":{"@type":"Organization","name":"Maxis Group d.o.o. Beograd"}}</script>\n')
        open(p, "w", encoding="utf-8").write(h.replace("</head>", tags + "</head>", 1))
    today = datetime.date.today().isoformat()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for f in pages:
        if f == "politika.html": continue
        sm += f'  <url><loc>{domain}/{"" if f=="index.html" else f}</loc><lastmod>{today}</lastmod></url>\n'
    open(os.path.join(OUT, "sitemap.xml"), "w").write(sm + "</urlset>\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /api/\n\nSitemap: {domain}/sitemap.xml\n")

import reviews as RV
import group_pages as GP
GROUP_SERVICES = GP.GROUP_SERVICES
link_cards, build_group_pages = GP.setup(globals())
import visa_test as VT                    # тест «Какие шансы получить визу в США» (test-viza-ssha.html)
build_test_page, inject_test_links = VT.setup(globals())

if __name__ == "__main__":
    build_index(); build_us_hub(); build_us_vnzh()
    for v in VISAS: build_visa(v, "us")
    for v in UK: build_visa(v, "uk")
    for c in COUNTRIES: build_country(c)
    build_eu_hub(); build_prices(); build_about(); build_guarantees(); build_faq_page(); build_blog(); build_contacts(); build_policy(); build_group_pages(); build_test_page(); build_404()
    embed_articles(); inject_test_links()
    finalize()
    print(sorted(f for f in os.listdir(OUT) if f.endswith(".html")))
    import build_en                      # английская версия /en/, переключатель RU/EN, hreflang, sitemap
    build_en.build()
