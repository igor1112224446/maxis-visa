// Maxis Visa — Worker: сайт (статические файлы) + CRM API.
// Данные хранятся в Durable Object на SQLite (CrmStore), один экземпляр "main".
import { DurableObject } from "cloudflare:workers";
import { replyFor } from "./reply.js";

const STAGES = ["new", "consult", "contract", "docs", "submit", "done", "lost"];
const FIELDS = ["name", "phone", "email", "direction", "citizenship", "source", "amount", "manager", "next_date", "comment"];
const SESSION_DAYS = 14;

const enc = new TextEncoder();
async function sha256(s) {
  const d = await crypto.subtle.digest("SHA-256", enc.encode(s));
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, "0")).join("");
}
function randHex(n) {
  const a = new Uint8Array(n); crypto.getRandomValues(a);
  return [...a].map((b) => b.toString(16).padStart(2, "0")).join("");
}
function safeEq(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
  let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}
function clip(v, n) { return v == null ? "" : String(v).slice(0, n).trim(); }

export class CrmStore extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.sql = ctx.storage.sql;
    this.sql.exec(`CREATE TABLE IF NOT EXISTS leads (
      id INTEGER PRIMARY KEY AUTOINCREMENT, created_at INTEGER, updated_at INTEGER,
      stage TEXT DEFAULT 'new', pos REAL DEFAULT 0,
      name TEXT, phone TEXT, email TEXT, direction TEXT, citizenship TEXT, source TEXT,
      amount REAL, manager TEXT, next_date TEXT, comment TEXT, page TEXT, ip TEXT)`);
    this.sql.exec(`CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT, lead_id INTEGER, at INTEGER, text TEXT)`);
    this.sql.exec(`CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, expires INTEGER)`);
    this.sql.exec(`CREATE TABLE IF NOT EXISTS settings (k TEXT PRIMARY KEY, v TEXT)`);
    this.sql.exec(`CREATE TABLE IF NOT EXISTS hits (key TEXT, at INTEGER)`);
  }

  // ---- rate limit (key = ip + action) ----
  hit(key, windowMs, max) {
    const now = Date.now();
    this.sql.exec(`DELETE FROM hits WHERE at < ?`, now - 24 * 3600e3);
    const n = this.sql.exec(`SELECT COUNT(*) AS c FROM hits WHERE key = ? AND at > ?`, key, now - windowMs).one().c;
    if (n >= max) return false;
    this.sql.exec(`INSERT INTO hits (key, at) VALUES (?, ?)`, key, now);
    return true;
  }
  clearHits(key) { this.sql.exec(`DELETE FROM hits WHERE key = ?`, key); }

  // ---- auth ----
  async passwordHash(envHash) {
    const r = this.sql.exec(`SELECT v FROM settings WHERE k = 'pass'`).toArray();
    return r.length ? r[0].v : envHash;
  }
  async login(login, password, ip, envLogin, envHash) {
    if (!this.hit("login:" + ip, 15 * 60e3, 10)) return { error: "Слишком много попыток. Подождите 15 минут." };
    const hash = await this.passwordHash(envHash);
    const ok = safeEq(clip(login, 100), envLogin) && safeEq(await sha256(clip(password, 200)), hash);
    if (!ok) return { error: "Неверный логин или пароль" };
    this.clearHits("login:" + ip);
    const token = randHex(32);
    this.sql.exec(`DELETE FROM sessions WHERE expires < ?`, Date.now());
    this.sql.exec(`INSERT INTO sessions (token, expires) VALUES (?, ?)`, token, Date.now() + SESSION_DAYS * 864e5);
    return { token };
  }
  check(token) {
    if (!token || token.length !== 64) return false;
    const r = this.sql.exec(`SELECT expires FROM sessions WHERE token = ?`, token).toArray();
    return r.length > 0 && r[0].expires > Date.now();
  }
  logout(token) { this.sql.exec(`DELETE FROM sessions WHERE token = ?`, token); return { ok: true }; }
  async changePassword(oldPass, newPass, envHash) {
    if (clip(newPass, 200).length < 8) return { error: "Новый пароль — минимум 8 символов" };
    const hash = await this.passwordHash(envHash);
    if (!safeEq(await sha256(clip(oldPass, 200)), hash)) return { error: "Текущий пароль неверный" };
    this.sql.exec(`INSERT OR REPLACE INTO settings (k, v) VALUES ('pass', ?)`, await sha256(newPass));
    this.sql.exec(`DELETE FROM sessions`);
    return { ok: true };
  }

  // ---- leads ----
  getSetting(k) { const r = this.sql.exec(`SELECT v FROM settings WHERE k = ?`, k).toArray(); return r.length ? r[0].v : null; }
  setSetting(k, v) { this.sql.exec(`INSERT OR REPLACE INTO settings (k, v) VALUES (?, ?)`, k, String(v)); return { ok: true }; }

  addLead(d, ip, fromSite) {
    if (fromSite && !this.hit("lead:" + ip, 3600e3, 10)) return { error: "Слишком много заявок с вашего адреса" };
    const now = Date.now();
    const name = clip(d.name, 120), phone = clip(d.phone, 60);
    if (!name && !phone) return { error: "Укажите имя или телефон" };
    const minPos = this.sql.exec(`SELECT COALESCE(MIN(pos), 0) AS m FROM leads WHERE stage = 'new'`).one().m;
    const amount = d.amount === "" || d.amount == null ? null : Number(d.amount) || null;
    const stage = STAGES.includes(d.stage) ? d.stage : "new";
    const r = this.sql.exec(
      `INSERT INTO leads (created_at, updated_at, stage, pos, name, phone, email, direction, citizenship, source, amount, manager, next_date, comment, page, ip)
       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) RETURNING id`,
      now, now, stage, minPos - 1, name, phone, clip(d.email, 120), clip(d.direction, 160), clip(d.citizenship, 80),
      clip(d.source, 60) || (fromSite ? "Сайт" : ""), amount, clip(d.manager, 80), clip(d.next_date, 20), clip(d.comment, 2000),
      clip(d.page, 200), fromSite ? clip(ip, 60) : "").one();
    return { ok: true, id: r.id };
  }
  list() {
    const leads = this.sql.exec(`SELECT * FROM leads ORDER BY stage, pos, id DESC`).toArray();
    const notes = this.sql.exec(`SELECT * FROM notes ORDER BY at DESC`).toArray();
    const by = {};
    for (const n of notes) (by[n.lead_id] = by[n.lead_id] || []).push(n);
    for (const l of leads) l.notes = by[l.id] || [];
    return { leads, stages: STAGES };
  }
  update(id, d) {
    const row = this.sql.exec(`SELECT id FROM leads WHERE id = ?`, id).toArray();
    if (!row.length) return { error: "Заявка не найдена" };
    const sets = [], vals = [];
    for (const f of FIELDS) {
      if (f in d) {
        sets.push(`${f} = ?`);
        vals.push(f === "amount" ? (d.amount === "" || d.amount == null ? null : Number(d.amount) || null) : clip(d[f], f === "comment" ? 2000 : 160));
      }
    }
    if ("stage" in d && STAGES.includes(d.stage)) { sets.push("stage = ?"); vals.push(d.stage); }
    if ("pos" in d && Number.isFinite(Number(d.pos))) { sets.push("pos = ?"); vals.push(Number(d.pos)); }
    if (!sets.length) return { ok: true };
    sets.push("updated_at = ?"); vals.push(Date.now());
    this.sql.exec(`UPDATE leads SET ${sets.join(", ")} WHERE id = ?`, ...vals, id);
    return { ok: true };
  }
  remove(id) {
    this.sql.exec(`DELETE FROM notes WHERE lead_id = ?`, id);
    this.sql.exec(`DELETE FROM leads WHERE id = ?`, id);
    return { ok: true };
  }
  addNote(id, text) {
    const t = clip(text, 2000);
    if (!t) return { error: "Пустая заметка" };
    this.sql.exec(`INSERT INTO notes (lead_id, at, text) VALUES (?, ?, ?)`, id, Date.now(), t);
    this.sql.exec(`UPDATE leads SET updated_at = ? WHERE id = ?`, Date.now(), id);
    return { ok: true };
  }
}

// ---------------- HTTP ----------------
const json = (data, status = 200, headers = {}) =>
  new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...headers } });

// Уведомление о заявке в Telegram с кнопками «Ответить» (готовый текст уже вставлен).
// Включается, если у Worker задан BOT_TOKEN (секрет) и выбран чат: в CRM → Настройки или переменной CHAT_ID.
async function notifyTelegram(env, lead, id, origin, chatId) {
  const c = (v, n) => String(v || "").replace(/[<>]/g, "").trim().slice(0, n);
  const rep = replyFor(lead);
  const text = "Заявка с сайта Maxis Visa №" + id + "\n" +
    `Имя: ${c(lead.name, 120)}\nКонтакт: ${c(lead.phone, 60)}\nНаправление: ${c(lead.direction, 160) || "не выбрано"}\n` +
    `Страница: ${c(lead.page, 200)}\n` + (lead.comment ? `\n${c(lead.comment, 1500)}\n` : "") + `\nОтвет клиенту:\n${rep.text}`;
  const row = [];
  if (rep.wa) row.push({ text: "Ответить в WhatsApp", url: rep.wa });
  if (rep.tg) row.push({ text: "Ответить в Telegram", url: rep.tg });
  const keyboard = [row, [{ text: "Открыть CRM", url: origin + "/admin/" }]].filter((r) => r.length);
  const send = (extra) => fetch(`https://api.telegram.org/bot${env.BOT_TOKEN}/sendMessage`, {
    method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ chat_id: chatId, text, ...extra }),
  });
  let r = await send({ reply_markup: { inline_keyboard: keyboard } });
  if (!r.ok) r = await send({}); // если Telegram не принял кнопку — хотя бы сама заявка
  if (!r.ok) throw new Error("telegram " + r.status);
}

const tg = (env, method, params) => fetch(`https://api.telegram.org/bot${env.BOT_TOKEN}/${method}`, {
  method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(params || {}),
}).then((r) => r.json()).catch(() => ({ ok: false, description: "нет связи с Telegram" }));

async function chatFor(env, store) { return (await store.getSetting("tg_chat")) || env.CHAT_ID || ""; }

// Группы, где бот недавно что-то видел (Telegram отдаёт события примерно за сутки).
async function telegramInfo(env, store) {
  if (!env.BOT_TOKEN) return { configured: false };
  const me = await tg(env, "getMe");
  const up = await tg(env, "getUpdates", { allowed_updates: ["message", "channel_post", "my_chat_member", "chat_member"] });
  const chats = new Map();
  for (const u of up.ok ? up.result : []) {
    for (const k of ["message", "edited_message", "channel_post", "my_chat_member", "chat_member"]) {
      const c = u[k] && u[k].chat;
      if (c && c.type !== "private") chats.set(String(c.id), { id: String(c.id), title: c.title || c.username || String(c.id), type: c.type });
    }
  }
  return {
    configured: true, bot: me.ok ? me.result.username : null, current: await chatFor(env, store),
    chats: [...chats.values()], error: up.ok ? null : up.description || "Telegram не отдал список чатов",
  };
}

function cookie(req, name) {
  const m = (req.headers.get("cookie") || "").match(new RegExp("(?:^|; )" + name + "=([^;]+)"));
  return m ? m[1] : "";
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    if (!url.pathname.startsWith("/api/")) return env.ASSETS.fetch(req);

    const store = env.CRM.get(env.CRM.idFromName("main"));
    const ip = req.headers.get("cf-connecting-ip") || "local";
    const method = req.method;
    const path = url.pathname;
    const login = env.ADMIN_LOGIN || "visamaxis";
    const passHash = env.ADMIN_PASSWORD_SHA256;

    // Любой изменяющий запрос — только JSON с нашего сайта
    if (method !== "GET") {
      const ct = req.headers.get("content-type") || "";
      if (!ct.includes("application/json")) return json({ error: "Bad request" }, 415);
      const origin = req.headers.get("origin");
      if (origin && new URL(origin).host !== url.host) return json({ error: "Forbidden" }, 403);
    }
    const body = method === "GET" || method === "DELETE" ? {} : await req.json().catch(() => ({}));

    // ---- публичное: заявка с сайта ----
    if (path === "/api/lead" && method === "POST") {
      if (body.website) return json({ ok: true }); // honeypot
      const lead = { name: body.name, phone: body.phone, direction: body.visa, comment: body.message, page: body.page };
      const r = await store.addLead(lead, ip, true);
      if (r.ok && env.BOT_TOKEN) {
        ctx.waitUntil(chatFor(env, store).then((chat) => chat && notifyTelegram(env, lead, r.id, url.origin, chat)).catch(() => {}));
      }
      return json(r, r.error ? 429 : 200);
    }

    // ---- вход / выход ----
    if (path === "/api/login" && method === "POST") {
      const r = await store.login(body.login, body.password, ip, login, passHash);
      if (r.error) return json(r, 401);
      return json({ ok: true }, 200, {
        "set-cookie": `mv_session=${r.token}; Path=/api; HttpOnly; Secure; SameSite=Strict; Max-Age=${SESSION_DAYS * 86400}`,
      });
    }
    const token = cookie(req, "mv_session");
    if (!(await store.check(token))) return json({ error: "Нужно войти" }, 401);

    if (path === "/api/logout" && method === "POST") {
      await store.logout(token);
      return json({ ok: true }, 200, { "set-cookie": "mv_session=; Path=/api; HttpOnly; Secure; SameSite=Strict; Max-Age=0" });
    }
    if (path === "/api/me" && method === "GET") return json({ ok: true, login });
    if (path === "/api/password" && method === "POST") {
      const r = await store.changePassword(body.old, body.new, passHash);
      return json(r, r.error ? 400 : 200);
    }
    if (path === "/api/telegram" && method === "GET") return json(await telegramInfo(env, store));
    if (path === "/api/telegram" && method === "POST") {
      if (!env.BOT_TOKEN) return json({ error: "Бот не подключён" }, 400);
      const chat = clip(body.chat_id, 40);
      if (!/^-?\d{3,20}$/.test(chat)) return json({ error: "Неверный номер чата" }, 400);
      const t = await tg(env, "sendMessage", { chat_id: chat, text: "Готово: заявки с сайта Maxis Visa будут приходить в этот чат." });
      if (!t.ok) return json({ error: "Telegram не отправил сообщение в этот чат: " + (t.description || "ошибка") }, 400);
      await store.setSetting("tg_chat", chat);
      return json({ ok: true, current: chat });
    }
    if (path === "/api/leads" && method === "GET") {
      const d = await store.list();
      for (const l of d.leads) l.reply = replyFor(l);
      return json(d);
    }
    if (path === "/api/leads" && method === "POST") return json(await store.addLead(body, ip, false));

    const m = path.match(/^\/api\/leads\/(\d+)(\/notes)?$/);
    if (m) {
      const id = Number(m[1]);
      if (m[2] && method === "POST") return json(await store.addNote(id, body.text));
      if (!m[2] && method === "PATCH") return json(await store.update(id, body));
      if (!m[2] && method === "DELETE") return json(await store.remove(id));
    }
    return json({ error: "Not found" }, 404);
  },
};
