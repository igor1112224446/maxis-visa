# Maxis Visa — сайт + CRM

Визовый центр в Белграде: сайт (`site/`) и CRM с канбаном (`site/admin/` + API в `worker/index.js`).
Работает на Cloudflare Workers; заявки хранятся в Durable Object (SQLite) — отдельная база не нужна.

## Адреса
- Сайт: `/`
- CRM: `/admin/` — логин `visamaxis`, начальный пароль задан в `wrangler.toml` (хэш). Смените его в CRM → Настройки.

## Выкладка
Cloudflare → Workers & Pages → Create application → From Git repository → этот репозиторий.
Build command — пусто, Deploy command — `npx wrangler deploy`.

Или с компьютера: `npm install && npx wrangler deploy`.

## Правка сайта
Страницы генерируются: `python3 build3.py` (он же собирает английскую версию `site/en/` через `build_en.py`; переводы — в `i18n/en.json`, новые русские тексты без перевода скрипт перечислит, `python3 build_en.py --extract` выпишет их в `i18n/en-todo.json`) (тексты — в `build.py`, `countries.py`, `extra_visas.py`, `build3.py`).
