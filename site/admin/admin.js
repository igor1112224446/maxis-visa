// Maxis Visa CRM — канбан, дашборд, список, карточка клиента.
(function () {
  var STAGES = [
    { id: "new", name: "Новые", color: "#FF4B1F" },
    { id: "consult", name: "Консультация", color: "#FFC93C" },
    { id: "contract", name: "Договор", color: "#8B5CF6" },
    { id: "docs", name: "Документы", color: "#2563EB" },
    { id: "submit", name: "Подача", color: "#0EA5E9" },
    { id: "done", name: "Готово", color: "#16A34A" },
    { id: "lost", name: "Отказ", color: "#9CA3AF" }
  ];
  var DIRECTIONS = [
    "Виза США B1/B2", "Виза США F-1", "Виза США J-1", "Виза США H-1B", "Виза США L-1", "Виза США O-1", "Виза США E-2", "Виза США K-1",
    "ВНЖ США: L-1A → Грин-карта EB-1C",
    "Германия: ВНЖ", "Германия: виза", "Италия: ВНЖ", "Италия: виза", "Франция: ВНЖ", "Франция: виза", "Португалия: ВНЖ", "Португалия: виза",
    "Гостевая виза в Великобританию", "Рабочая виза в Великобританию", "Не знаю, нужна консультация", "Другое"
  ];
  var state = { leads: [], view: "board", q: "", dir: "", sort: "created_at", desc: true, editing: null };
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  function esc(v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function fmtDate(ms) { if (!ms) return ""; var d = new Date(ms); return d.toLocaleDateString("ru-RU") + " " + d.toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" }); }
  function money(n) { return n ? Math.round(n).toLocaleString("ru-RU") + " €" : ""; }
  function stageName(id) { for (var i = 0; i < STAGES.length; i++) if (STAGES[i].id === id) return STAGES[i].name; return id; }
  function toast(t) { var el = $("#toast"); el.textContent = t; el.classList.add("show"); clearTimeout(toast.t); toast.t = setTimeout(function () { el.classList.remove("show"); }, 2200); }

  function api(method, url, body) {
    var opt = { method: method, headers: { "content-type": "application/json" }, credentials: "same-origin" };
    if (body !== undefined || method !== "GET") opt.body = JSON.stringify(body || {});
    if (method === "GET") delete opt.body;
    return fetch(url, opt).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (d) {
        if (r.status === 401 && url !== "/api/login") { showLogin(); throw new Error("auth"); }
        if (!r.ok || d.error) throw new Error(d.error || "Ошибка " + r.status);
        return d;
      });
    });
  }

  // ---------- вход ----------
  function showLogin() { $("#app").hidden = true; $("#login").hidden = false; $("#login-form [name=login]").focus(); }
  function showApp() { $("#login").hidden = true; $("#app").hidden = false; load(); }
  $("#login-form").addEventListener("submit", function (e) {
    e.preventDefault();
    var f = e.target; $("#login-err").textContent = "";
    api("POST", "/api/login", { login: f.login.value, password: f.password.value })
      .then(function () { f.reset(); showApp(); })
      .catch(function (err) { $("#login-err").textContent = err.message; });
  });
  $("#logout").addEventListener("click", function () { api("POST", "/api/logout").finally(showLogin); });

  // ---------- данные ----------
  function load() {
    return api("GET", "/api/leads").then(function (d) { state.leads = d.leads || []; render(); }).catch(function (e) { if (e.message !== "auth") toast(e.message); });
  }
  function filtered() {
    var q = state.q.toLowerCase();
    return state.leads.filter(function (l) {
      if (state.dir && l.direction !== state.dir) return false;
      if (!q) return true;
      return [l.name, l.phone, l.email, l.direction, l.comment, l.manager, l.citizenship].join(" ").toLowerCase().indexOf(q) !== -1;
    });
  }

  // ---------- вид ----------
  var TITLES = { board: "Канбан", dash: "Дашборд", list: "Все заявки", settings: "Настройки" };
  function setView(v) {
    state.view = v;
    $$(".nav").forEach(function (b) { b.classList.toggle("on", b.dataset.view === v); });
    ["board", "dash", "list", "settings"].forEach(function (x) { $("#v-" + x).hidden = x !== v; });
    $("#view-title").textContent = TITLES[v];
    $(".tools").style.visibility = v === "settings" ? "hidden" : "visible";
    render();
  }
  $$(".nav").forEach(function (b) { b.addEventListener("click", function () { setView(b.dataset.view); }); });
  $("#q").addEventListener("input", function (e) { state.q = e.target.value; render(); });
  $("#f-dir").addEventListener("change", function (e) { state.dir = e.target.value; render(); });

  function render() {
    if (state.view === "board") renderBoard();
    if (state.view === "dash") renderDash();
    if (state.view === "list") renderList();
  }

  // ---------- канбан ----------
  function today() { return new Date().toISOString().slice(0, 10); }
  function renderBoard() {
    var leads = filtered();
    $("#board").innerHTML = STAGES.map(function (s) {
      var items = leads.filter(function (l) { return l.stage === s.id; }).sort(function (a, b) { return a.pos - b.pos || b.id - a.id; });
      var sum = items.reduce(function (a, l) { return a + (l.amount || 0); }, 0);
      return '<div class="col" data-stage="' + s.id + '"><div class="col-head"><span><i class="dot" style="background:' + s.color + '"></i>' + esc(s.name) + '</span><span class="cnt">' + items.length + '</span></div>' +
        (sum ? '<div class="col-sum">' + money(sum) + '</div>' : "") +
        '<div class="col-body">' + (items.length ? items.map(cardHtml).join("") : '<div class="empty">Перетащите сюда</div>') + '</div></div>';
    }).join("");
    $$(".lead").forEach(function (el) {
      el.addEventListener("click", function () { openCard(Number(el.dataset.id)); });
      el.addEventListener("dragstart", function (e) { e.dataTransfer.setData("text/plain", el.dataset.id); el.classList.add("drag"); });
      el.addEventListener("dragend", function () { el.classList.remove("drag"); });
    });
    $$(".col").forEach(function (col) {
      col.addEventListener("dragover", function (e) { e.preventDefault(); col.classList.add("over"); });
      col.addEventListener("dragleave", function () { col.classList.remove("over"); });
      col.addEventListener("drop", function (e) {
        e.preventDefault(); col.classList.remove("over");
        var id = Number(e.dataTransfer.getData("text/plain")), stage = col.dataset.stage;
        var body = $(".col-body", col), cards = $$(".lead", body), pos = 0;
        var after = cards.filter(function (c) { var r = c.getBoundingClientRect(); return e.clientY > r.top + r.height / 2 && Number(c.dataset.id) !== id; });
        var ref = after.length ? find(Number(after[after.length - 1].dataset.id)) : null;
        var next = cards[after.length] && Number(cards[after.length].dataset.id) !== id ? find(Number(cards[after.length].dataset.id)) : null;
        if (ref && next) pos = (ref.pos + next.pos) / 2; else if (ref) pos = ref.pos + 1; else if (next) pos = next.pos - 1;
        move(id, stage, pos);
      });
    });
  }
  function cardHtml(l) {
    var due = l.next_date && l.next_date <= today() && l.stage !== "done" && l.stage !== "lost";
    return '<button type="button" class="lead" draggable="true" data-id="' + l.id + '"><b>' + esc(l.name || "Без имени") + '</b>' +
      '<span class="dir">' + esc(l.direction || "Направление не указано") + '</span>' +
      '<span class="row"><span>' + esc(l.phone) + '</span>' + (l.amount ? '<span class="amt">' + money(l.amount) + '</span>' : "") + '</span>' +
      '<span class="row"><span class="tag">' + esc(l.source || "—") + '</span>' + (l.next_date ? '<span class="' + (due ? "due" : "") + '">' + esc(l.next_date.split("-").reverse().join(".")) + '</span>' : '<span>' + esc(fmtDate(l.created_at).split(" ")[0]) + '</span>') + '</span></button>';
  }
  function find(id) { for (var i = 0; i < state.leads.length; i++) if (state.leads[i].id === id) return state.leads[i]; return null; }
  function move(id, stage, pos) {
    var l = find(id); if (!l) return;
    var prev = { stage: l.stage, pos: l.pos };
    l.stage = stage; l.pos = pos; renderBoard();
    api("PATCH", "/api/leads/" + id, { stage: stage, pos: pos }).then(function () { if (prev.stage !== stage) toast("Перенесено: " + stageName(stage)); })
      .catch(function (e) { l.stage = prev.stage; l.pos = prev.pos; renderBoard(); toast(e.message); });
  }

  // ---------- дашборд ----------
  function renderDash() {
    var L = filtered(), week = Date.now() - 7 * 864e5;
    var active = L.filter(function (l) { return ["new", "lost", "done"].indexOf(l.stage) === -1; });
    var done = L.filter(function (l) { return l.stage === "done"; });
    var pipe = active.reduce(function (a, l) { return a + (l.amount || 0); }, 0);
    var won = done.reduce(function (a, l) { return a + (l.amount || 0); }, 0);
    var due = L.filter(function (l) { return l.next_date && l.next_date <= today() && l.stage !== "done" && l.stage !== "lost"; });
    function bars(groups) {
      var max = Math.max.apply(null, groups.map(function (g) { return g[1]; }).concat([1]));
      return groups.map(function (g) { return '<div class="bar"><span>' + esc(g[0]) + '</span><span class="tr"><span class="fl" style="width:' + (g[1] / max * 100) + '%;' + (g[2] ? "background:" + g[2] : "") + '"></span></span><span>' + g[1] + '</span></div>'; }).join("") || '<p class="hint">Пока нет данных</p>';
    }
    var byDir = {}; L.forEach(function (l) { var k = l.direction || "Не указано"; byDir[k] = (byDir[k] || 0) + 1; });
    var bySrc = {}; L.forEach(function (l) { var k = l.source || "Не указано"; bySrc[k] = (bySrc[k] || 0) + 1; });
    function top(o) { return Object.keys(o).map(function (k) { return [k, o[k]]; }).sort(function (a, b) { return b[1] - a[1]; }).slice(0, 8); }
    $("#dash").innerHTML =
      '<div class="kpis"><div class="kpi"><small>Всего заявок</small><b>' + L.length + '</b></div>' +
      '<div class="kpi"><small>Новые за 7 дней</small><b>' + L.filter(function (l) { return l.created_at > week; }).length + '</b></div>' +
      '<div class="kpi"><small>В работе, сумма</small><b>' + (money(pipe) || "0 €") + '</b></div>' +
      '<div class="kpi"><small>Закрыто, сумма</small><b>' + (money(won) || "0 €") + '</b></div></div>' +
      '<div class="panels"><div class="panel"><h2>По этапам</h2>' + bars(STAGES.map(function (s) { return [s.name, L.filter(function (l) { return l.stage === s.id; }).length, s.color]; })) + '</div>' +
      '<div class="panel"><h2>По направлениям</h2>' + bars(top(byDir)) + '</div>' +
      '<div class="panel"><h2>Источники</h2>' + bars(top(bySrc)) + '</div>' +
      '<div class="panel"><h2>Пора связаться (' + due.length + ')</h2>' + (due.length ? due.slice(0, 8).map(function (l) { return '<div class="bar" style="grid-template-columns:1fr auto"><a href="#" data-open="' + l.id + '">' + esc(l.name || "Без имени") + ' — ' + esc(l.direction) + '</a><span>' + esc(l.next_date.split("-").reverse().join(".")) + '</span></div>'; }).join("") : '<p class="hint">Просроченных задач нет</p>') + '</div></div>';
    $$("[data-open]", $("#dash")).forEach(function (a) { a.addEventListener("click", function (e) { e.preventDefault(); openCard(Number(a.dataset.open)); }); });
  }

  // ---------- список ----------
  var COLS = [["created_at", "Дата"], ["name", "Имя"], ["phone", "Телефон"], ["direction", "Направление"], ["stage", "Этап"], ["source", "Источник"], ["amount", "Сумма"], ["manager", "Менеджер"], ["next_date", "След. шаг"]];
  function sorted() {
    var k = state.sort, d = state.desc ? -1 : 1;
    return filtered().slice().sort(function (a, b) { var x = a[k] == null ? "" : a[k], y = b[k] == null ? "" : b[k]; return x > y ? d : x < y ? -d : 0; });
  }
  function renderList() {
    var rows = sorted();
    $("#list-count").textContent = "Заявок: " + rows.length;
    $("#table").innerHTML = "<thead><tr>" + COLS.map(function (c) { return '<th data-k="' + c[0] + '">' + c[1] + (state.sort === c[0] ? (state.desc ? " ↓" : " ↑") : "") + "</th>"; }).join("") + "</tr></thead><tbody>" +
      rows.map(function (l) { return '<tr data-id="' + l.id + '"><td>' + esc(fmtDate(l.created_at)) + "</td><td>" + esc(l.name) + "</td><td>" + esc(l.phone) + "</td><td>" + esc(l.direction) + "</td><td>" + esc(stageName(l.stage)) + "</td><td>" + esc(l.source) + "</td><td>" + esc(money(l.amount)) + "</td><td>" + esc(l.manager) + "</td><td>" + esc(l.next_date) + "</td></tr>"; }).join("") + "</tbody>";
    $$("#table th").forEach(function (th) { th.addEventListener("click", function () { if (state.sort === th.dataset.k) state.desc = !state.desc; else { state.sort = th.dataset.k; state.desc = false; } renderList(); }); });
    $$("#table tbody tr").forEach(function (tr) { tr.addEventListener("click", function () { openCard(Number(tr.dataset.id)); }); });
  }
  $("#export").addEventListener("click", function () {
    var head = ["id", "Дата", "Имя", "Телефон", "Email", "Направление", "Гражданство", "Этап", "Источник", "Сумма", "Менеджер", "След. шаг", "Комментарий", "Страница"];
    var lines = [head].concat(sorted().map(function (l) { return [l.id, fmtDate(l.created_at), l.name, l.phone, l.email, l.direction, l.citizenship, stageName(l.stage), l.source, l.amount || "", l.manager, l.next_date, l.comment, l.page]; }));
    var csv = "﻿" + lines.map(function (r) { return r.map(function (v) { v = String(v == null ? "" : v); if (/^[=+\-@]/.test(v)) v = "'" + v; return '"' + v.replace(/"/g, '""') + '"'; }).join(";"); }).join("\n");
    var a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    a.download = "maxis-crm-" + today() + ".csv"; a.click();
  });

  // ---------- карточка ----------
  var form = $("#card");
  $("#dir-select").innerHTML = '<option value="">—</option>' + DIRECTIONS.map(function (d) { return "<option>" + esc(d) + "</option>"; }).join("");
  $("#f-dir").innerHTML = '<option value="">Все направления</option>' + DIRECTIONS.map(function (d) { return "<option>" + esc(d) + "</option>"; }).join("");
  $("#stage-select").innerHTML = STAGES.map(function (s) { return '<option value="' + s.id + '">' + esc(s.name) + "</option>"; }).join("");
  var FIELDS = ["name", "phone", "email", "citizenship", "direction", "stage", "source", "amount", "manager", "next_date", "comment"];

  function openCard(id) {
    var l = id ? find(id) : null;
    state.editing = l ? l.id : null;
    $("#card-title").textContent = l ? (l.name || "Заявка") : "Новая заявка";
    FIELDS.forEach(function (f) {
      var el = form.elements[f], v = l ? l[f] : (f === "stage" ? "new" : f === "source" ? "WhatsApp" : "");
      if (f === "direction" && v && DIRECTIONS.indexOf(v) === -1) { var o = document.createElement("option"); o.textContent = v; el.appendChild(o); }
      el.value = v == null ? "" : v;
    });
    var digits = l && l.phone ? l.phone.replace(/[^\d]/g, "") : "";
    var rep = l && l.reply;
    var wa = rep ? rep.wa : (digits ? "https://wa.me/" + digits : ""), tg = rep ? rep.tg : (digits ? "https://t.me/+" + digits : "");
    $("#quick").innerHTML = (wa ? '<a class="q-wa" target="_blank" rel="noopener" href="' + esc(wa) + '">' + (rep ? "Ответить в WhatsApp" : "WhatsApp") + '</a>' : "") +
      (tg ? '<a class="q-tg" target="_blank" rel="noopener" href="' + esc(tg) + '">' + (rep ? "Ответить в Telegram" : "Telegram") + '</a>' : "") +
      (digits ? '<a class="q-call" href="tel:+' + digits + '">Позвонить</a>' : "");
    $("#reply-box").hidden = !rep;
    $("#reply-text").textContent = rep ? rep.text : "";
    $("#notes-box").hidden = !l;
    $("#del").hidden = !l;
    $("#notes").innerHTML = l ? l.notes.map(function (n) { return "<li><small>" + esc(fmtDate(n.at)) + "</small>" + esc(n.text) + "</li>"; }).join("") : "";
    $("#card-meta").textContent = l ? "№ " + l.id + " · создана " + fmtDate(l.created_at) + (l.page ? " · страница: " + l.page : "") : "";
    $("#modal").hidden = false;
    form.elements.name.focus();
  }
  function closeCard() { $("#modal").hidden = true; state.editing = null; }
  $$("[data-close]").forEach(function (b) { b.addEventListener("click", closeCard); });
  $("#modal").addEventListener("click", function (e) { if (e.target.id === "modal") closeCard(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !$("#modal").hidden) closeCard(); });
  $("#add").addEventListener("click", function () { openCard(null); });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var d = {}; FIELDS.forEach(function (f) { d[f] = form.elements[f].value; });
    var p = state.editing ? api("PATCH", "/api/leads/" + state.editing, d) : api("POST", "/api/leads", d);
    p.then(function () { toast("Сохранено"); closeCard(); load(); }).catch(function (err) { toast(err.message); });
  });
  $("#del").addEventListener("click", function () {
    if (!state.editing) return;
    var btn = $("#del");
    if (btn.dataset.sure !== "1") { btn.dataset.sure = "1"; btn.textContent = "Точно удалить?"; setTimeout(function () { btn.dataset.sure = ""; btn.textContent = "Удалить"; }, 3000); return; }
    api("DELETE", "/api/leads/" + state.editing).then(function () { btn.dataset.sure = ""; btn.textContent = "Удалить"; toast("Удалено"); closeCard(); load(); }).catch(function (err) { toast(err.message); });
  });
  $("#note-btn").addEventListener("click", function () {
    var t = $("#note-text").value.trim(); if (!t || !state.editing) return;
    var id = state.editing;
    api("POST", "/api/leads/" + id + "/notes", { text: t }).then(function () { $("#note-text").value = ""; return load(); }).then(function () { openCard(id); }).catch(function (err) { toast(err.message); });
  });
  $("#reply-copy").addEventListener("click", function () {
    var t = $("#reply-text").textContent;
    (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(function () { toast("Текст скопирован"); })
      .catch(function () { var r = document.createRange(); r.selectNodeContents($("#reply-text")); var s = getSelection(); s.removeAllRanges(); s.addRange(r); toast("Выделено, нажмите Ctrl+C"); });
  });
  $("#note-text").addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); $("#note-btn").click(); } });

  // ---------- настройки ----------
  $("#pass-form").addEventListener("submit", function (e) {
    e.preventDefault(); var f = e.target; var msg = $("#pass-msg");
    api("POST", "/api/password", { old: f.old.value, new: f.new.value }).then(function () { f.reset(); msg.textContent = "Пароль изменён. Войдите заново."; setTimeout(showLogin, 1200); })
      .catch(function (err) { msg.textContent = err.message; });
  });

  function tgLoad() {
    var st = $("#tg-status"), box = $("#tg-chats");
    st.textContent = "Загрузка…"; box.innerHTML = "";
    return api("GET", "/api/telegram").then(function (d) {
      if (!d.configured) { st.textContent = "Бот не подключён: в Worker нет токена BOT_TOKEN."; return; }
      var bot = d.bot ? "@" + d.bot : "Бот";
      var cur = null; (d.chats || []).forEach(function (c) { if (c.id === d.current) cur = c; });
      st.textContent = bot + ". Заявки приходят в: " + (cur ? "«" + cur.title + "»" : d.current ? (/^-/.test(d.current) ? "группу " + d.current : "личный чат с ботом") : "никуда, чат не выбран") + ".";
      if (d.error) { box.innerHTML = '<p class="err">' + esc(d.error) + "</p>"; return; }
      if (!d.chats.length) { box.innerHTML = '<p class="hint">Групп пока не видно. Напишите сообщение в группе, где есть бот, и нажмите «Найти чаты» ещё раз.</p>'; return; }
      box.innerHTML = d.chats.map(function (c) {
        var on = c.id === d.current;
        return '<div class="tg-chat"><span>' + esc(c.title) + "</span>" + (on ? "<b>сюда приходят заявки</b>" : '<button type="button" class="btn primary" data-tg="' + esc(c.id) + '">Присылать сюда</button>') + "</div>";
      }).join("");
    }).catch(function (e) { if (e.message !== "auth") st.textContent = e.message; });
  }
  $("#tg-find").addEventListener("click", tgLoad);
  $("#tg-chats").addEventListener("click", function (e) {
    var b = e.target.closest("[data-tg]"); if (!b) return;
    b.disabled = true;
    api("POST", "/api/telegram", { chat_id: b.dataset.tg }).then(function () { toast("Готово, бот написал в этот чат"); tgLoad(); })
      .catch(function (err) { b.disabled = false; toast(err.message); });
  });
  $$('.nav[data-view="settings"]').forEach(function (n) { n.addEventListener("click", tgLoad); });

  // ---------- старт ----------
  setInterval(function () { if (!$("#app").hidden && $("#modal").hidden) load(); }, 60000);
  fetch("/api/me", { credentials: "same-origin" }).then(function (r) { if (r.ok) { showApp(); setView("board"); } else showLogin(); }).catch(showLogin);
})();
