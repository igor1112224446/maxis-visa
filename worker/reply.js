// Maxis Visa — готовый ответ клиенту на заявку с сайта.
// Текст Игоря; в него подставляется выбранная клиентом виза в нужном падеже.

// Значение из списка «Направление» на сайте -> как оно звучит после «на получение ...»
const VISA_PHRASE = {
  "ВНЖ США: L-1A → Грин-карта EB-1C": "ВНЖ в США по программе L-1A с переходом на грин-карту EB-1C",
  "Виза США B1/B2": "визы США B1/B2",
  "Виза США F-1": "визы США F-1",
  "Виза США J-1": "визы США J-1",
  "Виза США H-1B": "визы США H-1B",
  "Виза США L-1": "визы США L-1",
  "Виза США O-1": "визы США O-1",
  "Виза США E-2": "визы США E-2",
  "Виза США K-1": "визы США K-1",
  "Германия: ВНЖ": "ВНЖ в Германии",
  "Германия: виза": "визы в Германию",
  "Италия: ВНЖ": "ВНЖ в Италии",
  "Италия: виза": "визы в Италию",
  "Франция: ВНЖ": "ВНЖ во Франции",
  "Франция: виза": "визы во Францию",
  "Португалия: ВНЖ": "ВНЖ в Португалии",
  "Португалия: виза": "визы в Португалию",
  "Гостевая виза в Великобританию": "гостевой визы в Великобританию",
  "Рабочая виза в Великобританию": "рабочей визы в Великобританию",
  "Сербия: ВНЖ / ПМЖ": "ВНЖ или ПМЖ в Сербии",
  "Сербия: ВНЖ через недвижимость": "ВНЖ в Сербии через недвижимость",
  "Сербия: виза талантов": "визы талантов в Сербии",
  "Сербия: юридический адрес": "юридического адреса в Белграде",
};
// Услуги, где «на получение» не подходит: полная фраза после «на».
const OTHER_PHRASE = {
  "Сербия: ИП / DOO": "регистрацию ИП или DOO в Сербии",
  "Сербия: банковский счёт": "открытие банковского счёта в Сербии",
};

export function replyText(direction) {
  const d = String(direction || "").trim();
  const what = VISA_PHRASE[d];
  const middle = what
    ? `вы оставляли заявку на нашем сайте на получение ${what}.`
    : OTHER_PHRASE[d]
      ? `вы оставляли заявку на нашем сайте на ${OTHER_PHRASE[d]}.`
      : "вы оставляли заявку на нашем сайте на консультацию."; // «Не знаю, нужна консультация» или пусто
  return `Здравствуйте. Это визовый центр Maxis Visa, ${middle} Когда вам было бы удобно созвониться, чтобы обсудить детали?`;
}

// Заявка с английской версии сайта (/en/): страница помечена «[EN] » — отвечаем по-английски.
const EN_PHRASE = {
  "ВНЖ США: L-1A → Грин-карта EB-1C": "US residency through the L-1A visa and an EB-1C Green Card",
  "Виза США B1/B2": "a US B1/B2 visa",
  "Виза США F-1": "a US F-1 visa",
  "Виза США J-1": "a US J-1 visa",
  "Виза США H-1B": "a US H-1B visa",
  "Виза США L-1": "a US L-1 visa",
  "Виза США O-1": "a US O-1 visa",
  "Виза США E-2": "a US E-2 visa",
  "Виза США K-1": "a US K-1 visa",
  "Германия: ВНЖ": "a residence permit in Germany",
  "Германия: виза": "a visa to Germany",
  "Италия: ВНЖ": "a residence permit in Italy",
  "Италия: виза": "a visa to Italy",
  "Франция: ВНЖ": "a residence permit in France",
  "Франция: виза": "a visa to France",
  "Португалия: ВНЖ": "a residence permit in Portugal",
  "Португалия: виза": "a visa to Portugal",
  "Гостевая виза в Великобританию": "a UK Standard Visitor visa",
  "Рабочая виза в Великобританию": "a UK Skilled Worker visa",
  "Сербия: ВНЖ / ПМЖ": "temporary or permanent residence in Serbia",
  "Сербия: ИП / DOO": "registering a sole proprietorship or a DOO company in Serbia",
  "Сербия: банковский счёт": "opening a bank account in Serbia",
  "Сербия: ВНЖ через недвижимость": "a Serbian residence permit based on property ownership",
  "Сербия: виза талантов": "a Serbian residence permit for talents",
  "Сербия: юридический адрес": "a registered business address in Belgrade",
};

export function isEnglish(lead) {
  return /^\[EN\]/.test(String((lead && lead.page) || ""));
}

export function replyTextEn(direction) {
  const what = EN_PHRASE[String(direction || "").trim()];
  const middle = what ? `you left a request on our website about ${what}.` : "you left a request for a consultation on our website.";
  return `Hello! This is Maxis Visa, the visa agency in Belgrade: ${middle} When would be a good time for a call to discuss the details?`;
}

// Поле «Телефон, WhatsApp или Telegram» -> куда писать.
// Возвращает { phone: "381612120425" } или { tg: "username" } или {}.
export function contactOf(raw) {
  const s = String(raw || "").trim();
  const m = s.match(/(?:t\.me\/|telegram\.me\/|^@)([A-Za-z][A-Za-z0-9_]{3,31})\b/i);
  if (m) return { tg: m[1] };
  if (/^[A-Za-z][A-Za-z0-9_]{4,31}$/.test(s)) return { tg: s }; // ник без @
  let digits = s.replace(/\D/g, "");
  if (!digits) return {};
  const plus = /^\s*\+/.test(s);
  if (!plus) {
    if (digits.startsWith("00")) digits = digits.slice(2);
    else if (/^0[1-9]\d{6,9}$/.test(digits)) digits = "381" + digits.slice(1); // сербский 06x...
    else if (/^8\d{10}$/.test(digits)) digits = "7" + digits.slice(1); // российский 8 9xx...
  }
  if (digits.length < 8 || digits.length > 15) return {};
  return { phone: digits };
}

// Готовый текст и ссылки «написать клиенту» с этим текстом.
export function replyFor(lead) {
  const text = isEnglish(lead) ? replyTextEn(lead.direction) : replyText(lead.direction);
  const c = contactOf(lead.phone);
  const q = encodeURIComponent(text);
  return {
    text,
    wa: c.phone ? `https://wa.me/${c.phone}?text=${q}` : "",
    tg: c.phone ? `https://t.me/+${c.phone}?text=${q}` : c.tg ? `https://t.me/${c.tg}?text=${q}` : "",
  };
}
