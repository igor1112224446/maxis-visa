# -*- coding: utf-8 -*-
"""Тест «Какие шансы получить визу в США» (B1/B2) — страница test-viza-ssha.html.

Вопросы, баллы и тексты результата — здесь, в QUIZ (русский и английский рядом).
Логика теста — в test-viza.js (копируется в site/assets/test-viza.js).
Ответы теста уходят в CRM вместе с заявкой (поле «Комментарий»).

Как считается оценка: BASE + баллы выбранных ответов, результат от 5 до 95.
Флаг "cap" у ответа ограничивает итог сверху (например, нарушения визового режима).
Тест — ориентир по типичным причинам отказа (статья 214(b)), а не прогноз: решение принимает консул.
"""
import json, os, re, shutil

SLUG = "test-viza-ssha"
BASE = 35
LEVELS = [  # (от, ключ) — по убыванию
    (75, "high"), (55, "good"), (35, "mid"), (0, "low"),
]

# Каждый ответ: (ru, en, баллы, плюс_ru, плюс_en, минус_ru, минус_en, флаги)
def A(ru, en, pts=0, plus=None, minus=None, **flags):
    return {"ru": ru, "en": en, "p": pts,
            "plus": list(plus) if plus else None, "minus": list(minus) if minus else None, **flags}

QUESTIONS = [
 {"ru": "Ваш статус в Сербии", "en": "Your status in Serbia",
  "hint_ru": "Посольство США в Белграде принимает заявления от граждан Сербии и от тех, кто живёт здесь с ВНЖ.",
  "hint_en": "The US Embassy in Belgrade accepts applications from Serbian citizens and from people who live here with a residence permit.",
  "a": [A("Гражданин(ка) Сербии", "Serbian citizen", 10, ("Вы подаёте в стране своего гражданства", "You apply in your own country of citizenship")),
        A("ВНЖ в Сербии больше года", "Serbian residence permit for over a year", 6, ("Вы давно живёте в Сербии", "You have lived in Serbia for a long time")),
        A("ВНЖ в Сербии меньше года", "Serbian residence permit for under a year", -4, None,
          ("Недавний переезд: консул внимательнее проверит связи с Сербией", "A recent move: the consul will look more closely at your ties to Serbia")),
        A("ВНЖ ещё нет", "No residence permit yet", -15, None,
          ("Без ВНЖ подать на визу США в Белграде нельзя — сначала нужен вид на жительство", "Without a residence permit you can't apply for a US visa in Belgrade, so a permit comes first"),
          noresidence=True)]},
 {"ru": "Сколько вам лет?", "en": "How old are you?",
  "a": [A("До 18 лет", "Under 18", 0),
        A("18–25 лет", "18–25", -6, None, ("Молодой возраст без семьи и долгого стажа — частая причина отказа", "Young applicants without a family or long work history are often refused")),
        A("26–40 лет", "26–40", 2),
        A("41–60 лет", "41–60", 6, ("Зрелый возраст и устоявшаяся жизнь", "A settled life at a mature age")),
        A("Старше 60 лет", "Over 60", 6, ("Зрелый возраст и устоявшаяся жизнь", "A settled life at a mature age"))]},
 {"ru": "Семейное положение", "en": "Family status",
  "a": [A("В браке, есть дети", "Married with children", 6, ("Семья — сильная причина вернуться", "Your family is a strong reason to return")),
        A("В браке, детей нет", "Married, no children", 3, ("Брак говорит о прочных связях", "Marriage shows strong ties")),
        A("Не в браке, есть дети", "Not married, with children", 3, ("Дети — сильная причина вернуться", "Your children are a strong reason to return")),
        A("Не в браке, детей нет", "Not married, no children", -2)]},
 {"ru": "Чем вы занимаетесь?", "en": "What do you do?",
  "a": [A("Работаю по найму в Сербии", "Employed in Serbia", 10, ("Официальная работа в Сербии", "Official employment in Serbia")),
        A("Свой бизнес или ИП в Сербии", "Own business or sole proprietorship in Serbia", 10, ("Свой бизнес в Сербии", "Your own business in Serbia")),
        A("Работаю удалённо на компанию из другой страны", "Remote work for a company abroad", 4, None,
          ("Удалённую работу важно подтвердить договором и поступлениями на счёт", "Remote work needs to be backed by a contract and payments to your account")),
        A("Фриланс без оформления", "Freelance, not registered", -4, None,
          ("Доход без оформления сложно подтвердить", "Unregistered income is hard to prove")),
        A("Учусь", "Student", 0, None, ("Студентам важно показать учёбу и того, кто оплачивает поездку", "Students need to show their studies and who pays for the trip")),
        A("На пенсии", "Retired", 6, ("Пенсия — стабильный доход", "A pension is a stable income")),
        A("Сейчас не работаю", "Not working at the moment", -12, None,
          ("Нет работы — главный повод для отказа по статье 214(b)", "No job is the main reason for refusals under section 214(b)"))]},
 {"ru": "Как долго вы на текущей работе или в своём деле?", "en": "How long have you been in your current job or business?",
  "a": [A("Больше 3 лет", "Over 3 years", 8, ("Долгий стаж на одном месте", "A long time in one job")),
        A("1–3 года", "1–3 years", 4),
        A("Меньше года", "Under a year", -4, None, ("Стаж меньше года консул может посчитать слабой связью", "Under a year in a job may look like a weak tie to the consul")),
        A("Не работаю, учусь или на пенсии", "Not working, studying or retired", 0)]},
 {"ru": "Ваш доход в месяц", "en": "Your monthly income",
  "hint_ru": "Личный доход до налогов, в евро.", "hint_en": "Your personal income before tax, in euros.",
  "a": [A("Больше 3 000 €", "Over €3,000", 10, ("Высокий доход", "A high income")),
        A("1 500–3 000 €", "€1,500–3,000", 7, ("Хороший подтверждённый доход", "A good income")),
        A("700–1 500 €", "€700–1,500", 3),
        A("Меньше 700 €", "Under €700", -5, None, ("Доход может не покрывать поездку в США", "Your income may not cover a trip to the US")),
        A("Постоянного дохода нет", "No regular income", -10, None, ("Без своего дохода важно показать, кто оплачивает поездку", "Without your own income you need to show who pays for the trip"))]},
 {"ru": "Есть ли у вас недвижимость в собственности?", "en": "Do you own property?",
  "a": [A("Да, в Сербии", "Yes, in Serbia", 6, ("Недвижимость в Сербии", "Property in Serbia")),
        A("Да, в стране гражданства", "Yes, in my country of citizenship", 3, ("Недвижимость в стране гражданства", "Property in your country of citizenship")),
        A("Да, и там, и там", "Yes, in both", 7, ("Недвижимость в Сербии и в стране гражданства", "Property in Serbia and in your country of citizenship")),
        A("Нет", "No", 0)]},
 {"ru": "Куда вы ездили за последние 5 лет?", "en": "Where have you travelled in the last 5 years?",
  "a": [A("Был(а) в США и вернулся(ась) вовремя", "I've been to the US and left on time", 15, ("Вы уже были в США и соблюли сроки", "You've been to the US before and kept to the rules")),
        A("Шенген, Великобритания, Канада или Япония", "Schengen, the UK, Canada or Japan", 8, ("Хорошая визовая история", "A good visa history")),
        A("Только безвизовые страны", "Only visa-free countries", 1, None, ("Без виз в развитые страны история поездок слабее", "Without visas to developed countries your travel history is weaker")),
        A("Почти не выезжал(а)", "I've hardly travelled abroad", -6, None, ("Нет истории поездок", "No travel history"))]},
 {"ru": "Были ли отказы в визе США?", "en": "Have you ever been refused a US visa?",
  "a": [A("Не подавался(ась)", "I've never applied", 0),
        A("Нет, визу США давали", "No, I've had US visas", 5, ("Раньше вам уже давали визу США", "You've been granted a US visa before")),
        A("Был один отказ больше года назад", "One refusal more than a year ago", -8, None, ("Прошлый отказ: важно показать, что изменилось", "A past refusal: you need to show what has changed")),
        A("Был отказ в последние 12 месяцев", "A refusal in the last 12 months", -15, None, ("Свежий отказ: без изменений в ситуации повторная подача рискованна", "A recent refusal: reapplying without changes in your situation is risky")),
        A("Отказов было несколько", "Several refusals", -22, None, ("Несколько отказов подряд — перед новой подачей нужен разбор", "Several refusals in a row: your case needs a review before a new application"))]},
 {"ru": "Были ли нарушения визового режима в любой стране?", "en": "Have you ever broken visa or immigration rules in any country?",
  "hint_ru": "Например, остались дольше разрешённого срока или получили запрет на въезд.", "hint_en": "For example, overstayed or were banned from entering.",
  "a": [A("Нет", "No", 0),
        A("Да, задерживался(ась) дольше срока", "Yes, I overstayed", -25, None, ("Превышение срока пребывания сильно снижает шансы", "An overstay greatly lowers your chances"), cap=30),
        A("Да, была депортация или запрет на въезд", "Yes, I was deported or banned", -40, None, ("Депортация или запрет на въезд — нужна консультация до подачи", "Deportation or an entry ban: get advice before applying"), cap=15)]},
 {"ru": "Цель поездки", "en": "Purpose of the trip",
  "a": [A("Туризм", "Tourism", 2),
        A("Деловые встречи, выставка или конференция", "Business meetings, a trade fair or a conference", 4, ("Понятная деловая цель", "A clear business purpose")),
        A("В гости к родственникам или друзьям", "Visiting family or friends", 0),
        A("Лечение", "Medical treatment", 0, None, ("Для лечения понадобятся документы от клиники и подтверждение оплаты", "For treatment you'll need papers from the clinic and proof of payment")),
        A("Пока не решил(а)", "Not decided yet", -6, None, ("Неясная цель поездки настораживает консула", "An unclear purpose makes the consul cautious"))]},
 {"ru": "Живут ли в США ваши близкие родственники?", "en": "Do close relatives of yours live in the US?",
  "hint_ru": "Супруг(а), дети, родители, братья или сёстры.", "hint_en": "Spouse, children, parents, brothers or sisters.",
  "a": [A("Нет", "No", 2),
        A("Да, граждане США или с грин-картой", "Yes, US citizens or green card holders", -3, None,
          ("Родственники в США: консул проверит, что вы не собираетесь остаться", "Relatives in the US: the consul will check that you don't plan to stay")),
        A("Да, ждут статус или просили убежище", "Yes, waiting for status or asked for asylum", -10, None,
          ("Родственники без постоянного статуса в США повышают риск отказа", "Relatives without permanent status in the US raise the risk of refusal"))]},
]

RESULTS = {
 "high": {"ru": ("Высокие шансы", "Ваш профиль похож на профиль тех, кому обычно одобряют визу. Теперь важно без ошибок заполнить анкету DS-160 и уверенно пройти собеседование."),
          "en": ("High chances", "Your profile looks like those of people who usually get a visa. What matters now is a DS-160 form without mistakes and a confident interview.")},
 "good": {"ru": ("Хорошие шансы", "Сильных сторон больше, чем слабых. Пункты, которые консул может уточнить, стоит закрыть документами и подготовкой к собеседованию."),
          "en": ("Good chances", "You have more strengths than weak points. The points the consul may ask about are worth covering with documents and interview practice.")},
 "mid":  {"ru": ("Средние шансы", "Есть факторы риска: без подготовки подача может закончиться отказом по статье 214(b). Менеджер подскажет, чем усилить кейс и когда лучше подавать."),
          "en": ("Average chances", "There are risk factors: without preparation the application may be refused under section 214(b). A manager will suggest how to strengthen your case and when to apply.")},
 "low":  {"ru": ("Низкие шансы", "Сейчас риск отказа высокий. Лучше не спешить: отказ остаётся в визовой истории. Менеджер подскажет, что изменить и когда подавать."),
          "en": ("Low chances", "Right now the risk of refusal is high. It's better not to rush: a refusal stays in your visa history. A manager will suggest what to change and when to apply.")},
}

UI = {
 "ru": {"q": "Вопрос", "of": "из", "back": "Назад", "start": "Начать тест", "again": "Пройти заново",
        "score": "из 100", "plus": "Что помогает", "minus": "Что стоит усилить", "none_minus": "Явных слабых мест тест не нашёл.",
        "none_plus": "Сильных сторон по ответам пока мало — их можно усилить документами.",
        "noresidence": "Подать на визу США в Белграде можно только с ВНЖ Сербии или сербским гражданством. Maxis Group оформляет ВНЖ в Сербии — менеджер расскажет, с чего начать.",
        "scale": ["Низкие", "Средние", "Хорошие", "Высокие"],
        "note": "Оценка по типичным причинам отказа, а не прогноз. Решение принимает только консул посольства США после собеседования."},
 "en": {"q": "Question", "of": "of", "back": "Back", "start": "Start the test", "again": "Take the test again",
        "score": "out of 100", "plus": "What helps", "minus": "What to strengthen", "none_minus": "The test found no obvious weak points.",
        "none_plus": "Your answers show few strengths so far — documents can help strengthen them.",
        "noresidence": "You can apply for a US visa in Belgrade only with a Serbian residence permit or Serbian citizenship. Maxis Group arranges Serbian residence permits, and a manager will tell you where to start.",
        "scale": ["Low", "Average", "Good", "High"],
        "note": "This is an estimate based on common refusal reasons, not a forecast. Only the US Embassy consul decides, after the interview."},
}


def data():
    """JSON для test-viza.js: оба языка сразу, скрипт берёт язык страницы."""
    out = {"base": BASE, "levels": LEVELS, "questions": [], "results": RESULTS, "ui": UI}
    for q in QUESTIONS:
        out["questions"].append({"ru": q["ru"], "en": q["en"], "hint_ru": q.get("hint_ru", ""), "hint_en": q.get("hint_en", ""), "a": q["a"]})
    return json.dumps(out, ensure_ascii=False).replace("</", "<\\/")


FACTORS = [
 ("building", "Связи со страной проживания", "Работа, семья, жильё и бизнес в Сербии или стране гражданства. Это главное, что проверяет консул по статье 214(b)."),
 ("wallet", "Доход и деньги на поездку", "Подтверждённый доход и средства, которые соответствуют маршруту и сроку поездки."),
 ("passport", "История поездок", "Визы в США, Шенген, Великобританию и вовремя завершённые поездки показывают, что вы соблюдаете правила."),
 ("target", "Понятная цель", "Туризм, деловые встречи или визит к близким — план поездки должен сходиться с анкетой и документами."),
 ("shield", "Отказы и нарушения", "Прошлые отказы и превышение сроков пребывания нужно честно указать в анкете и учесть при подготовке."),
 ("doc", "Анкета без ошибок", "Ответы на собеседовании должны совпадать с анкетой DS-160. Расхождения — частая причина отказа."),
]

FAQ = [
 ("Насколько точен тест?", "Тест даёт ориентир: он учитывает факторы, на которые консулы чаще всего смотрят по статье 214(b). Точная оценка возможна только после разбора документов — её даёт менеджер на бесплатной консультации."),
 ("Если результат низкий, подавать нельзя?", "Подавать можно, но риск отказа выше. Отказ остаётся в визовой истории, поэтому лучше сначала усилить кейс: например, подождать стажа на новой работе или подготовить документы о доходе."),
 ("Что такое статья 214(b)?", "Это норма закона США, по которой консул отказывает, если заявитель не убедил его, что вернётся домой после поездки. Это самая частая причина отказов в туристической визе."),
 ("Куда попадают мои ответы?", "Ответы теста остаются в вашем браузере. Менеджер увидит их, только если вы оставите заявку после результата."),
]


def setup(g):
    head, hero, form, cards, sign, faq, note, write, foot, counter, OUT, ROOT = (
        g["head"], g["hero"], g["form"], g["cards"], g["sign"], g["faq"], g["note"], g["write"], g["foot"], g["counter"], g["OUT"],
        os.path.dirname(os.path.abspath(g["__file__"])))

    def lead_form():
        f = form("B1/B2", "Бесплатный разбор результата", fid="test-form")
        hidden = '<input type="hidden" name="message" value="">'
        return f.replace('<button class="btn btn-primary" type="submit">', hidden + '<button class="btn btn-primary" type="submit">', 1)

    def build_test_page():
        b = head("Тест: шансы получить визу в США B1/B2 | Maxis Visa",
                 "Бесплатный тест из 12 вопросов: оцените шансы на туристическую визу США B1/B2 при подаче в Белграде и узнайте, что усилить.")
        facts = [("", "Вопросов", "12"), ("", "Время", "около 2 минут"), ("", "Подача", "в посольство США в Белграде"), ("", "Стоимость", "бесплатно, без регистрации")]
        b += hero('<a href="vizy-ssha.html">США</a> / Тест', sign("?", "Тест на шансы"), "Какие у вас шансы получить <em>визу в США</em>",
                  "Ответьте на 12 вопросов о работе, доходе, поездках и визовой истории. Тест покажет примерную оценку шансов на туристическую или деловую визу B1/B2 и что на неё влияет.",
                  "", '<a href="#test" class="btn btn-primary">Пройти тест</a><a href="viza-b1-b2.html" class="btn btn-ghost">О визе B1/B2</a>', facts, single=True)
        b += f'''<section class="section white" id="test"><div class="container"><div class="quiz" data-quiz>
<div class="quiz-box" data-q><noscript><p>Чтобы пройти тест, включите JavaScript в браузере или напишите нам — оценим шансы на консультации.</p></noscript></div>
<div class="quiz-result" data-result hidden><div class="quiz-sum" data-sum></div>
<div class="quiz-lead"><p class="quiz-lead-p">Менеджер посмотрит ваши ответы и подскажет, что усилить перед подачей. Ответы теста придут вместе с заявкой.</p>{lead_form()}</div></div>
</div></div></section>
<script type="application/json" id="quiz-data">{data()}</script>
<section class="section"><div class="container"><div class="sec-head">{sign("i", "На что смотрит консул")}<h2>Что влияет на решение по визе B1/B2</h2><p class="lead">Консул решает за несколько минут собеседования. Он оценивает, вернётесь ли вы домой после поездки.</p></div>{cards(FACTORS)}
{note('Хотите разобрать ваш случай подробно? Запишитесь на <a href="#form">бесплатную консультацию</a> — менеджер скажет, каких документов не хватает.')}</div></section>
<section class="section white"><div class="container"><div class="sec-head">{sign("?", "Вопросы")}<h2>Вопросы о тесте</h2></div>{faq(FAQ)}</div></section>
{counter("B1/B2")}'''
        page = b + foot()
        page = page.replace('<script src="assets/app.js"></script>', '<script src="assets/app.js"></script>\n<script src="assets/test-viza.js"></script>', 1)
        write(SLUG + ".html", page)
        shutil.copy(os.path.join(ROOT, "test-viza.js"), os.path.join(OUT, "assets", "test-viza.js"))

    def promo():
        return (f'<section class="section white promo-sec"><div class="container"><div class="test-promo">'
                f'<div>{sign("?", "Тест на 2 минуты")}<h2>Узнайте свои шансы на визу в США</h2>'
                f'<p>12 вопросов о работе, доходе и поездках — и вы увидите, что помогает получить визу, а что стоит усилить.</p></div>'
                f'<a href="{SLUG}.html" class="btn btn-primary">Пройти тест</a></div></div></section>')

    def inject_links():
        """Блок-приглашение на тест (продолжает предыдущий белый раздел): главная — после цен, США — после табло, B1/B2 — перед стоимостью."""
        spots = {"index.html": '<div class="arrivals">', "vizy-ssha.html": None, "viza-b1-b2.html": 'id="price"'}
        for f, marker in spots.items():
            p = os.path.join(OUT, f)
            h = open(p, encoding="utf-8").read()
            if marker == '<div class="arrivals">':
                i = h.index(marker)
            elif marker:
                i = h.rindex("<section", 0, h.index(marker))
            else:  # после раздела, который идёт за шапкой
                i = h.index("</section>", h.index('<section class="hero')) + len("</section>")
                i = h.index("</section>", i) + len("</section>")
            assert 'class="section white' in h[h.rindex("<section", 0, i):i], f + ": перед блоком теста должен быть белый раздел"
            h = h[:i] + promo() + h[i:]
            open(p, "w", encoding="utf-8").write(h)

    return build_test_page, inject_links
