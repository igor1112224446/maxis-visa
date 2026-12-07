# -*- coding: utf-8 -*-
# Версия 2: США + ВНЖ в Германию, Италию, Францию, Португалию (+ Великобритания).
# Выполняется внутри build.py (exec), поэтому видит все его функции и переменные.
from countries import COUNTRIES
import glob as _glob

for _f in _glob.glob(os.path.join(OUT, "*.html")):
    os.remove(_f)

EXTRA = [v for v in EXTRA if v["region"] == "uk"]
ALL = VISAS + EXTRA
for _c in COUNTRIES:
    REGIONS[_c["region"]] = {"label": "ВНЖ и визы в Европу", "hub": "evropa.html", "badge": _c["flag"], "card": "RESIDENCE · " + _c["flag"]}
REGIONS["uk"].update({"label": "ВНЖ и визы в Европу", "hub": "evropa.html"})

def visa_menu2():
    out = "".join(f'<a href="{c["slug"]}.html"><span class="dd-code">{c["flag"]}</span><div><b>ВНЖ {c["of"]}</b><span>{c["short"]}</span></div></a>' for c in COUNTRIES)
    out += "".join(f'<a href="{v["slug"]}.html"><span class="dd-code">UK</span><div><b>{v["name"]}</b><span>{v["short"]}</span></div></a>' for v in EXTRA)
    return out

def li(items, cls="checks"):
    return f'<ul class="{cls}">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"

def kv_table(rows, head=("Статья", "Сумма")):
    return ('<div class="table-wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"
            + "".join(f'<tr><td>{a}</td><td class="price-cell wrap">{b}</td></tr>' for a, b in rows) + "</table></div>")

def country_cards(items=None):
    items = items or COUNTRIES
    out = []
    for c in items:
        out.append(f'''<a class="city country" href="{c["slug"]}.html">{landmarks.mini_scene(c["region"], c["c1"], c["c2"])}
<div><span class="flag-badge">{c["flag"]}</span><h3>ВНЖ {c["of"]}</h3><p>{c["short"]}</p>
<div class="visa-meta"><div><span>Сопровождение</span><b>{c["from"]}</b></div><div><span>Сроки</span><b>{c["term"]}</b></div></div>
<span class="more">Подробнее →</span></div></a>''')
    return '<div class="cities">' + "".join(out) + "</div>"

def package_cards(pk):
    out = []
    for i, (t, price, note, inc) in enumerate(pk):
        cls = " featured" if i == 0 else ""
        out.append(f'''<div class="pkg{cls}"><h3>{t}</h3><div class="pkg-price">{price}</div><small>{note}</small>{li(inc)}<a href="#form" class="btn {"btn-primary" if i==0 else "btn-ghost"}">Оставить заявку</a></div>''')
    return f'<div class="pkgs n{len(pk)}">' + "".join(out) + "</div>"

def timeline_html(tl):
    return '<div class="tl">' + "".join(f'<div class="tl-item"><span class="tl-dot">{i+1}</span><div><b>{a}</b><p>{b}</p></div></div>' for i, (a, b) in enumerate(tl)) + "</div>"

def build_country(c):
    b = head(c["title"], c["desc"])
    b += f'''<section class="hero"><div class="container">
<div><div class="crumbs"><a href="index.html">Главная</a> / <a href="evropa.html">Европа</a> / {c["name"]}</div>
<span class="eyebrow">ВНЖ {c["of"]}</span><h1>{c["h1"]}</h1><p class="lead">{c["lead"]}</p>
<div class="facts">{"".join(fact_html(*f) for f in c["facts"])}</div>
<div class="hero-ctas"><a href="#form" class="btn btn-primary">Получить консультацию</a><a href="#price" class="btn btn-ghost">Стоимость</a></div></div>
<div class="hero-art">{hero_art("ВНЖ " + c["flag"], c["region"])}</div>
</div></section>
<section class="section alt"><div class="container"><div class="note big">{ic("info")}<span><b>Как проходит оформление.</b> {c["how"]}</span></div></div></section>
'''
    if c.get("advantages"):
        b += f'''<section class="section"><div class="container"><div class="sec-head center"><span class="eyebrow">Passeport Talent</span><h2>Главные преимущества программы</h2></div>
{cards3(c["advantages"])}</div></section>'''
    if c.get("tracks_compare"):
        t = c["tracks_compare"]
        rows = "".join("<tr>" + f"<td><b>{r[0]}</b></td>" + "".join(f"<td>{x}</td>" for x in r[1:]) + "</tr>" for r in t["rows"])
        b += f'''<section class="section alt"><div class="container"><div class="sec-head"><span class="eyebrow">Программы</span><h2>Три трека Passeport Talent</h2><p class="lead">Выбираем трек на аудите — по вашему опыту, проекту и бюджету.</p></div>
<div class="table-wrap"><table class="compare"><tr><th>Критерий</th>{"".join(f"<th>{x}</th>" for x in t["cols"])}</tr>{rows}</table></div></div></section>'''
    if c["programs"]:
        b += f'''<section class="section"><div class="container"><div class="sec-head"><span class="eyebrow">Основания</span><h2>Программы ВНЖ {c["of"]}</h2><p class="lead">Подберём основание под вашу цель переезда, доход и состав семьи.</p></div>
<div class="grid g3">{"".join(f'<div class="card"><div class="icon-box">{ic(i)}</div><span class="prog-code">{code}</span><h3>{t}</h3><p>{d}</p></div>' for i, t, code, d in c["programs"])}</div></div></section>'''
    docs2 = (f'<div><span class="eyebrow">{"Этап 2" if c["region"]=="de" else "Программа"}</span><h2>{c["stage2_title"]}</h2>{li(c["stage2"])}</div>' if c["stage2"] else
             f'<div><span class="eyebrow">Сроки</span><h2>Сколько времени занимает</h2>{timeline_html(c["timeline"])}</div>')
    b += f'''<section class="section alt"><div class="container split">
<div><span class="eyebrow">Документы</span><h2>{c["stage1_title"]}</h2>{li(c["stage1"])}
<div class="note warn">{ic("info")}<span>Точный список зависит от программы. Персональный чек-лист составим после консультации.</span></div></div>
{docs2}</div></section>'''
    if c["stage2"]:
        b += f'''<section class="section"><div class="container"><div class="sec-head"><span class="eyebrow">Сроки</span><h2>Сколько времени занимает</h2></div>{timeline_html(c["timeline"])}</div></section>'''
    extras = ""
    if c.get("extras"):
        extras = f'<h3 style="margin:40px 0 14px">Дополнительные услуги</h3>{kv_table(c["extras"], ("Услуга", "Стоимость"))}'
    b += f'''<section class="section{" alt" if c["stage2"] else ""}" id="price"><div class="container">
<div class="sec-head"><span class="eyebrow">Стоимость</span><h2>Стоимость ВНЖ {c["of"]}</h2><p class="lead">Цена сопровождения фиксируется в договоре. Государственные сборы оплачиваются отдельно напрямую.</p></div>
{package_cards(c["packages"])}{extras}
<h3 style="margin:40px 0 14px">Обязательные сборы и финансовые требования</h3>{kv_table(c["fees"], ("Статья", "Сумма"))}
<p class="fine">Сборы указаны по данным на декабрь 2026 года и могут меняться. Актуальные суммы проверяем перед подачей.</p>
</div></section>'''
    t = c.get("tourist")
    if t:
        b += f'''<section class="section stars-off alt" id="shengen"><div class="container">
<div class="sec-head"><span class="eyebrow">Шенген C</span><h2>{t["title"]}</h2><p class="lead">{t["intro"]}</p></div>
<div class="split"><div><h3 style="margin-bottom:14px">Необходимые документы</h3>{li(t["docs"])}<div class="note">{ic("clock")}<span>{t["terms"]}</span></div></div>
<div>{package_cards([("Шенгенская виза под ключ", t["price"], t["price_note"], t["includes"])])}
<h3 style="margin:28px 0 14px">Сборы</h3>{kv_table(t["fees"], ("Статья", "Сумма"))}
<p class="fine">Живёте в Сербии? Подаём и через консульства в Белграде — стоимость назовём на консультации.</p></div></div>
</div></section>'''
    b += f'''{founder_block()}
<section class="section alt"><div class="container"><div class="sec-head center"><span class="eyebrow">FAQ</span><h2>Вопросы о ВНЖ {c["of"]}</h2></div>{faq_html(c["faq"], center=True)}</div></section>
<section class="section"><div class="container"><div class="sec-head"><span class="eyebrow">Другие страны</span><h2>Смотрите также</h2></div>{country_cards([x for x in COUNTRIES if x is not c])}</div></section>
{cta_band(c["flag"], "form")}'''
    b += foot()
    write(c["slug"] + ".html", b)

def build_eu_hub():
    b = head("ВНЖ и визы в Европу: Германия, Италия, Франция, Португалия | Maxis Visa", "ВНЖ и визы в Германию, Италию, Францию и Португалию, визы в Великобританию: программы, документы, сроки и стоимость сопровождения.")
    b += page_hero("Европа", "Европа", "ВНЖ и визы <em>в Европу</em>", "Оформляем вид на жительство и национальные визы D в Германию, Италию, Францию и Португалию, туристические шенгенские визы и визы в Великобританию.")
    rows = "".join(f'<tr><td><a href="{c["slug"]}.html"><b>{c["name"]}</b></a></td><td>{c["short"]}</td><td>{c["term"]}</td><td class="price-cell">{c["from"]}</td></tr>' for c in COUNTRIES)
    b += f'''<section class="section alt"><div class="container">{country_cards()}</div></section>
<section class="section"><div class="container"><div class="sec-head"><span class="eyebrow">Сравнение</span><h2>Страны в одной таблице</h2></div>
<div class="table-wrap"><table><tr><th>Страна</th><th>Программы</th><th>Сроки</th><th>Сопровождение</th></tr>{rows}</table></div></div></section>
<section class="section alt"><div class="container"><div class="sec-head"><span class="eyebrow">Великобритания</span><h2>Визы в Великобританию</h2></div>{visa_cards(EXTRA).replace('grid g4','grid g2')}</section>
<section class="section"><div class="container"><div class="sec-head"><span class="eyebrow">Этапы</span><h2>Как проходит оформление</h2></div>{steps_html("eu")}</div></section>
{cta_band()}'''
    b += foot(); write("evropa.html", b)

MAIN_FAQ = [
 ("В какие страны вы оформляете визы и ВНЖ?", "Визы в США всех основных категорий, ВНЖ и национальные визы в Германию, Италию, Францию и Португалию, туристические шенгенские визы в Италию и Португалию, а также визы в Великобританию."),
 ("Где подавать на визу США, если я живу в Сербии?", "В консульском отделе посольства США в Белграде. С сентября 2025 года заявление нужно подавать в стране гражданства или постоянного проживания, поэтому иностранцам с сербским ВНЖ удобно подавать здесь."),
 ("На каком языке проходит собеседование в посольстве США в Белграде?", "Консульский отдел в Белграде проводит интервью только на английском, сербском или русском языке."),
 ("Сколько стоит туристическая виза в США?", "Наше сопровождение по визе B1/B2 — 1 000 € за человека. Консульский сбор ($185 на сегодня) оплачивается отдельно."),
 ("Сколько стоит ВНЖ в Европе?", "Сопровождение под ключ: Германия — от 3 000 €, Италия — от 5 000 €, Португалия — от 5 600 €, Франция по программе Passeport Talent — 13 000 €. Государственные сборы оплачиваются отдельно."),
 ("Вы гарантируете результат?", "Решение принимает только консульство или миграционная служба, и честная компания не может его гарантировать. Мы отвечаем за качество подготовки: правильный выбор программы, сильный пакет документов и сопровождение на каждом этапе."),
]

def build_index():
    b = head("Визы в США и ВНЖ в Европе под ключ | Maxis Visa", "Визы в США, ВНЖ и визы в Германию, Италию, Францию и Португалию, визы в Великобританию. Туристическая виза в США — 1 000 €. Для граждан России и жителей Сербии.")
    b += f'''<section class="hero"><div class="container">
<div><span class="eyebrow">Визы и ВНЖ из Белграда</span>
<h1>Визы в США и ВНЖ в Европе <em>под ключ</em></h1>
<p class="lead">Оформляем визы в США и Великобританию, вид на жительство в Германии, Италии, Франции и Португалии. Подбираем программу, готовим документы и ведём вас до паспорта с визой или карты резидента.</p>
<div class="facts">{fact_html("plane","США","визы всех основных категорий")}{fact_html("map","Европа","ВНЖ в 4 странах ЕС")}{fact_html("wallet","Виза в США B1/B2","1 000 € за человека")}{fact_html("chat","Консультация","бесплатно, на русском")}</div>
<div class="hero-ctas"><a href="#form" class="btn btn-primary">Бесплатная консультация</a><a href="#napravleniya" class="btn btn-ghost">Все направления</a></div>
<div class="trust"><span><b>✓</b> США</span><span><b>✓</b> Германия</span><span><b>✓</b> Италия</span><span><b>✓</b> Франция</span><span><b>✓</b> Португалия</span><span><b>✓</b> Великобритания</span></div></div>
{form_card()}
</div></section>

<section class="section alt" id="napravleniya"><div class="container">
<div class="sec-head"><span class="eyebrow">Европа</span><h2>ВНЖ и визы в Европу</h2><p class="lead">Вид на жительство через национальную визу D: работа, бизнес, пассивный доход, удалённая работа, учёба и инвестиции.</p></div>
{country_cards()}
</div></section>

<section class="section"><div class="container">
<div class="sec-head"><span class="eyebrow">США</span><h2>Визы в США</h2><p class="lead">Подаём в посольство США в Белграде — собеседование можно пройти на русском языке.</p></div>
{visa_cards()}
</div></section>

<section class="section alt"><div class="container">
<div class="package"><div class="left"><span class="eyebrow">Популярная услуга</span><h3 style="font-size:24px;margin-bottom:6px">Туристическая виза в США B1/B2 «под ключ»</h3><p style="margin-bottom:24px">Ведём дело от первой консультации до паспорта с визой.</p>
<ul class="checks two"><li>Оценка кейса и шансов</li><li>Заполнение анкеты DS-160</li><li>Запись на собеседование в Белграде</li><li>Помощь с оплатой сбора</li><li>Проверка документов</li><li>Пробное собеседование</li></ul></div>
<div class="right"><span style="color:#CFDDFF;font-weight:600">Стоимость сопровождения</span><div class="price"><span class="price-gold">1 000 €</span><small> / чел.</small></div><p>Консульский сбор посольства США ($185) оплачивается отдельно.</p><a href="viza-b1-b2.html" class="btn btn-white">Подробнее</a></div></div>
</div></section>

<section class="section"><div class="container"><div class="sec-head"><span class="eyebrow">Великобритания</span><h2>Визы в Великобританию</h2></div>
{visa_cards(EXTRA).replace('grid g4','grid g2')}</div></section>

<section class="section alt"><div class="container">
<div class="sec-head center"><span class="eyebrow">Что мы делаем</span><h2>Берём на себя всю бумажную работу</h2><p class="lead">Вы занимаетесь планами на переезд или поездку — мы отвечаем за документы, сроки и подачу.</p></div>
{cards3(WE_DO_EU)}
</div></section>

{founder_block()}

<section class="section alt"><div class="container"><div class="sec-head"><span class="eyebrow">Как мы работаем</span><h2>Процесс оформления — 6 шагов</h2></div>{steps_html("eu")}</div></section>

<section class="section"><div class="container"><div class="sec-head center"><span class="eyebrow">FAQ</span><h2>Частые вопросы</h2></div>
{faq_html(MAIN_FAQ, center=True)}<div style="text-align:center;margin-top:28px"><a href="faq.html" class="btn btn-ghost">Все вопросы и ответы</a></div></div></section>

<section class="section alt"><div class="container"><div class="sec-head center"><span class="eyebrow">Гарантии</span><h2>Наши обязательства перед клиентом</h2></div>{cards3(GUARANTEES)}</div></section>

<section class="section"><div class="container">
<div class="sec-head" style="display:flex;justify-content:space-between;align-items:end;max-width:none;gap:20px;flex-wrap:wrap"><div><span class="eyebrow">Блог</span><h2>Полезное о визах</h2></div><a href="blog.html" class="btn btn-ghost">Все статьи</a></div>
{posts_grid()}</div></section>

{cta_band()}
'''
    b += foot()
    write("index.html", b)

def build_prices():
    b = head("Цены на визы и ВНЖ — США, Германия, Италия, Франция, Португалия | Maxis Visa", "Стоимость сопровождения: виза в США B1/B2 — 1 000 €, ВНЖ Германии от 3 000 €, Италии от 5 000 €, Португалии от 5 600 €, Франции Passeport Talent — 13 000 €.", "ceny")
    b += page_hero("Цены", "Цены", "Стоимость услуг — <em>прозрачно</em>", "Цена сопровождения фиксируется в договоре. Государственные сборы показываем отдельно — вы оплачиваете их напрямую.")
    eu_rows = ""
    for c in COUNTRIES:
        for t, price, note, _ in c["packages"]:
            eu_rows += f'<tr><td><a href="{c["slug"]}.html"><b>{c["name"]}</b></a></td><td>{t}</td><td class="price-cell">{price}</td></tr>'
        if c.get("tourist"):
            eu_rows += f'<tr><td><a href="{c["slug"]}.html#shengen"><b>{c["name"]}</b></a></td><td>Туристическая шенгенская виза (подача в России)</td><td class="price-cell">{c["tourist"]["price"]}</td></tr>'
        for t, price in c.get("extras", []):
            eu_rows += f'<tr><td>{c["name"]}</td><td>{t}</td><td class="price-cell">{price}</td></tr>'
    us_rows = "".join(f'<tr><td><a href="{v["slug"]}.html"><b>{v["name"]}</b></a></td><td>{v["short"]}</td><td class="price-cell">{v["price"]}{" / чел." if v["slug"]=="viza-b1-b2" else ""}</td></tr>' for v in ALL)
    b += f'''<section class="section alt"><div class="container"><div class="sec-head"><span class="eyebrow">Европа</span><h2>ВНЖ и визы в Европу</h2></div>
<div class="table-wrap"><table><tr><th>Страна</th><th>Услуга</th><th>Стоимость</th></tr>{eu_rows}</table></div></div></section>
<section class="section"><div class="container"><div class="sec-head"><span class="eyebrow">США и Великобритания</span><h2>Визы в США и Великобританию</h2></div>
<div class="table-wrap"><table><tr><th>Услуга</th><th>Что это</th><th>Стоимость</th></tr>{us_rows}<tr><td><b>Консультация</b></td><td>Подбор визы или программы и оценка шансов</td><td class="price-cell">бесплатно</td></tr></table></div>
<p class="fine">Государственные сборы для каждой страны указаны на её странице.</p></div></section>
{cta_band()}'''
    b += foot(); write("ceny.html", b)

_old_build_faq = build_faq
def build_faq():
    allq = MAIN_FAQ + [q for c in COUNTRIES for q in c["faq"]] + [q for v in ALL for q in v["faq"]]
    b = head("Вопросы и ответы о визах и ВНЖ | Maxis Visa", "Ответы на частые вопросы об оформлении виз в США и Великобританию, ВНЖ в Германии, Италии, Франции и Португалии.")
    b += page_hero("Вопросы и ответы", "FAQ", "Вопросы и ответы <em>о визах и ВНЖ</em>", "Собрали самые частые вопросы клиентов. Не нашли свой — спросите на бесплатной консультации.")
    b += f'<section class="section alt"><div class="container">{faq_html(allq, center=True)}</div></section>{cta_band()}'
    b += foot(); write("faq.html", b)
