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
  const text = replyText(lead.direction);
  const c = contactOf(lead.phone);
  const q = encodeURIComponent(text);
  return {
    text,
    wa: c.phone ? `https://wa.me/${c.phone}?text=${q}` : "",
    tg: c.phone ? `https://t.me/+${c.phone}?text=${q}` : c.tg ? `https://t.me/${c.tg}?text=${q}` : "",
  };
}
