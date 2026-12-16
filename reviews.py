# -*- coding: utf-8 -*-
"""Отзывы клиентов Maxis Visa — блок «Отзывы» на главной и на странице «О компании».

Как добавить отзыв: допишите словарь в REVIEWS и пересоберите сайт (python3 build3.py).
Только настоящие отзывы и только с согласия клиента (имя, фото).

  {
    "name": "Ирина",                         # имя, как клиент согласился его показать
    "service": "Виза в США B1/B2",           # услуга (подпись под именем)
    "href": "viza-b1-b2.html",               # страница услуги (можно не указывать)
    "text": "Текст отзыва…",                 # можно в несколько абзацев через пустую строку
    "photo": "assets/reviews/irina.jpg",     # фото (положить в site/assets/reviews/); без фото будет буква имени
    "name_en": "Irina",                      # для английской версии /en/
    "service_en": "US B1/B2 visa",
    "text_en": "Review text…",
  },

Пока список пуст, блок на сайте не показывается.
Для предпросмотра: MAXIS_REVIEWS_PREVIEW=1 python3 build3.py — блок соберётся с карточками-образцами
(помечены «Образец»), их нельзя выкладывать на живой сайт.
"""
import os, re, html

REVIEWS = [
    {"name": "Дмитрий Белов", "service": "Шенгенская виза", "href": "evropa.html#vizy",
     "text": "Обращался к Джульетте по поводу шенгенской визы. С первой консультации получил чёткую и конкретную информацию: какие условия, какие шансы на одобрение и сколько ждать. Визу получил без проблем. Всем доволен, рекомендую!",
     "name_en": "Dmitry Belov", "service_en": "Schengen visa",
     "text_en": "I contacted Julietta about a Schengen visa. From the very first consultation I got clear, specific information: what the requirements are, what the chances of approval are and how long to wait. I got the visa without any problems. Very happy with everything, I recommend them!"},
    {"name": "Ирина Щербакова", "service": "Виза в Испанию", "href": "evropa.html#vizy",
     "text": "Обращалась в агентство за помощью с оформлением визы в Испанию и ни разу не пожалела. Работала с Джульеттой — огромное ей спасибо! Всё прошло чётко, слаженно и оперативно. Особенно ценно, что когда возникла непредвиденная ситуация, Джульетта подробно всё объяснила и предложила рабочие варианты решения. В агентстве действительно нацелены на результат. Визу в итоге получила!",
     "name_en": "Irina Shcherbakova", "service_en": "Visa to Spain",
     "text_en": "I turned to the agency for help with a visa to Spain and never regretted it once. I worked with Julietta, a huge thank you to her! Everything went clearly, smoothly and quickly. What I valued most was that when an unexpected situation came up, Julietta explained everything in detail and offered workable solutions. The agency is truly focused on results. In the end, I got the visa!"},
    {"name": "Елена Ларенько", "service": "Шенгенская виза", "href": "evropa.html#vizy",
     "text": "Большое желание оставить отзыв! Я сотрудничала с Джульетой. С первого обращения мне была дана четкая и конкретная информация по шенгену: условия, вероятность, сроки ожидания!! Дальше, до момента получения информации о визе, ничего не менялось в озвученном! Все так и получилось, как сказала Джульета. Да, я иногда переспрашивала одно и тоже, но мне сотрудник терпеливо повторяла информацию или напоминала ссылкой, что уже все это обговаривали! Итог: виза в паспорте, приятное и позитивное ощущение от обращения и помощи. Джульета, спасибо Вам, еще раз, огромное!!! Команде и фирме больших успехов!!! Конечно, буду рекомендовать и делиться контактами! Фото сделала, когда приезжала за паспортом!",
     "name_en": "Elena Larenko", "service_en": "Schengen visa",
     "text_en": "I really want to leave a review! I worked with Julietta. From my very first request I was given clear, specific information about the Schengen visa: the requirements, the chances and the waiting time!! After that, right up to the moment I heard about the visa, nothing changed from what I had been told! Everything turned out exactly as Julietta said. Yes, sometimes I asked about the same thing again, but she patiently repeated the information or reminded me with a link that we had already discussed it all! The result: a visa in my passport and a pleasant, positive feeling about the whole experience and the help. Julietta, thank you once again, enormously!!! Great success to the team and the company!!! Of course I will recommend you and share your contacts! I took the photo when I came to pick up my passport!"},
    {"name": "Рустэм Овелян", "service": "Туристическая виза в США B1/B2", "href": "viza-b1-b2.html",
     "text": "Оформляли через эту компанию американские турвизы для меня и девушки. Отдельная благодарность менеджеру Игорю за отличную работу (всем, кто планирует обращаться, советую записываться к нему). Документы собрали вовремя, каждый шаг был понятен. Получали визы в Сербии — одобрение прошло быстро, без каких-либо сложностей, ровно как и предсказывал Игорь. Рекомендую!",
     "name_en": "Rustem Ovelyan", "service_en": "US B1/B2 tourist visa",
     "text_en": "We got US tourist visas for me and my girlfriend through this company. Special thanks to the manager Igor for his excellent work (to anyone planning to contact them, I recommend booking with him). The documents were collected on time, and every step was clear. We got the visas in Serbia: the approval went quickly, without any difficulties, exactly as Igor had predicted. I recommend them!"},
]

ON_HOME = 3          # сколько отзывов на главной; остальные — на странице «О компании»

# Карточки-образцы только для предпросмотра (на живой сайт не попадают).
SAMPLES = [
    {"name": "Имя клиента", "service": "Виза в США B1/B2", "href": "viza-b1-b2.html", "sample": True,
     "text": "Образец карточки. Здесь будет настоящий отзыв клиента: как прошла подача, сколько заняло время, что понравилось в работе.",
     "name_en": "Client name", "service_en": "US B1/B2 visa",
     "text_en": "Sample card. A real client review will go here: how the application went, how long it took, what they liked about working with us."},
    {"name": "Имя клиента", "service": "ВНЖ Сербии", "href": "vnzh-serbiya.html", "sample": True,
     "text": "Образец карточки с длинным текстом. Если отзыв длинный, текст внутри карточки прокручивается, а сама карточка остаётся такой же высоты, как соседние.\n\nВторой абзац отзыва. Так карточки на компьютере стоят ровным рядом, а на телефоне — друг под другом.",
     "name_en": "Client name", "service_en": "Serbian residence permit",
     "text_en": "Sample card with a long text. If a review is long, the text scrolls inside the card, and the card keeps the same height as the others.\n\nSecond paragraph of the review. On a computer the cards stand in an even row, and on a phone one under another."},
    {"name": "Имя клиента", "service": "ВНЖ Германии", "href": "vnzh-germaniya.html", "sample": True,
     "text": "Образец карточки без фото: если клиент не хочет показывать фото, вместо него будет первая буква имени.",
     "name_en": "Client name", "service_en": "German residence permit",
     "text_en": "Sample card without a photo: if a client doesn't want to show a photo, the first letter of the name is shown instead.", "no_photo": True},
]

QUOTE = ('<svg class="rv-q" viewBox="0 0 48 36" aria-hidden="true"><path d="M0 36V21.6C0 9.8 6.2 2.6 18.6 0l2.2 5.2C13.9 7.3 10.6 11 '
         '10.2 16.2H19V36H0zm27 0V21.6C27 9.8 33.2 2.6 45.6 0l2.2 5.2C40.9 7.3 37.6 11 37.2 16.2H46V36H27z"/></svg>')

SAMPLE_PHOTO = ("data:image/svg+xml," + re.sub(r"\s+", " ", """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 120'>
<rect width='120' height='120' fill='%23E5E7EB'/><circle cx='60' cy='47' r='22' fill='%239CA3AF'/>
<path d='M18 120c4-26 22-40 42-40s38 14 42 40z' fill='%239CA3AF'/></svg>""").strip())


def items():
    if REVIEWS:
        return REVIEWS
    return SAMPLES if os.environ.get("MAXIS_REVIEWS_PREVIEW") == "1" else []


def _paras(text):
    return "".join(f"<p>{html.escape(p.strip(), quote=False)}</p>" for p in re.split(r"\n\s*\n", text.strip()) if p.strip())


def card(r):
    e = lambda s: html.escape(s, quote=True)
    if r.get("photo"):
        ph = f'<img class="rv-photo" src="{e(r["photo"])}" alt="{e(r["name"])}" loading="lazy" width="112" height="112">'
    elif r.get("sample") and not r.get("no_photo"):
        ph = f'<img class="rv-photo" src="{SAMPLE_PHOTO}" alt="" width="112" height="112">'
    else:
        ph = f'<span class="rv-photo rv-ini" aria-hidden="true">{e(r["name"].strip()[:1].upper())}</span>'
    svc = r.get("service", "")
    if svc:
        svc = f'<a class="rv-svc" href="{e(r["href"])}">{e(svc)}</a>' if r.get("href") else f'<span class="rv-svc">{e(svc)}</span>'
    mark = '<span class="rv-sample">Образец</span>' if r.get("sample") else ""
    return (f'<figure class="review{" is-sample" if r.get("sample") else ""}">{mark}{QUOTE}{ph}'
            f'<figcaption><b>{e(r["name"])}</b>{svc}</figcaption>'
            f'<div class="rv-text" tabindex="0">{_paras(r["text"])}</div></figure>')


def section(sign, page="index"):
    """HTML блока. page="index" — главная (первые ON_HOME), "about" — все отзывы."""
    rs = items()
    if not rs:
        return ""
    shown = rs[:ON_HOME] if page == "index" else rs
    more = (f'<div style="margin-top:28px"><a href="o-kompanii.html#otzyvy" class="btn btn-ghost">Все отзывы</a></div>'
            if page == "index" and len(rs) > ON_HOME else "")
    return (f'<section class="section white" id="otzyvy"><div class="container"><div class="sec-head">{sign("“", "Отзывы")}'
            f'<h2>Отзывы клиентов</h2><p class="lead">Что говорят клиенты, которые оформили визы и ВНЖ вместе с Maxis Visa.</p></div>'
            f'<div class="reviews">{"".join(card(r) for r in shown)}</div>{more}</div></section>')


def tm_en():
    """Переводы для build_en.py (ключ — русский текст так, как его видит словарь: подпись карточки — <1>имя</1><2>услуга</2>)."""
    n = lambda s: re.sub(r"\s+", " ", s).strip()
    tm = {}
    for r in REVIEWS + SAMPLES:
        name, name_en = n(r["name"]), n(r.get("name_en") or r["name"])
        svc, svc_en = n(r.get("service", "")), n(r.get("service_en") or r.get("service", ""))
        tm[f"<1>{name}</1><2>{svc}</2>" if svc else f"<1>{name}</1>"] = f"<1>{name_en}</1><2>{svc_en}</2>" if svc else f"<1>{name_en}</1>"
        if name_en != name:
            tm[name] = name_en                              # alt у фото
            tm.setdefault(name[:1].upper(), name_en[:1].upper())   # буква вместо фото
        if r.get("text_en"):
            ru_p = [n(p) for p in re.split(r"\n\s*\n", r["text"].strip()) if p.strip()]
            en_p = [n(p) for p in re.split(r"\n\s*\n", r["text_en"].strip()) if p.strip()]
            tm.update(zip(ru_p, en_p))
    return tm
