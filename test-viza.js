// Maxis Visa — тест «Какие шансы получить визу в США». Данные теста — в <script id="quiz-data"> (visa_test.py).
(function () {
  var root = document.querySelector("[data-quiz]"), src = document.getElementById("quiz-data");
  if (!root || !src) return;
  var D;
  try { D = JSON.parse(src.textContent); } catch (e) { return; }
  var L = document.documentElement.lang === "en" ? "en" : "ru";
  var T = D.ui[L], Q = D.questions;
  var box = root.querySelector("[data-q]"), res = root.querySelector("[data-result]"), sum = root.querySelector("[data-sum]");
  var answers = [], step = 0;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  function showQuestion() {
    var q = Q[step];
    box.innerHTML = "";
    var top = el("div", "quiz-top");
    top.appendChild(el("span", "quiz-count", T.q + " " + (step + 1) + " " + T.of + " " + Q.length));
    if (step > 0) {
      var back = el("button", "quiz-back", "← " + T.back);
      back.type = "button";
      back.addEventListener("click", function () { step--; showQuestion(); });
      top.appendChild(back);
    }
    box.appendChild(top);
    var bar = el("div", "quiz-bar"), fill = el("span");
    fill.style.width = Math.round(step / Q.length * 100) + "%";
    bar.appendChild(fill); box.appendChild(bar);
    var h = el("h3", "quiz-q", q[L]); h.tabIndex = -1; h.id = "quiz-q";
    box.appendChild(h);
    var hint = q["hint_" + L];
    if (hint) box.appendChild(el("p", "quiz-hint", hint));
    var list = el("div", "quiz-opts");
    list.setAttribute("role", "group"); list.setAttribute("aria-labelledby", "quiz-q");
    q.a.forEach(function (a, i) {
      var b = el("button", "quiz-opt" + (answers[step] === i ? " on" : ""), a[L]);
      b.type = "button";
      b.setAttribute("aria-pressed", answers[step] === i ? "true" : "false");
      b.addEventListener("click", function () {
        answers[step] = i;
        if (step < Q.length - 1) { step++; showQuestion(); } else { showResult(); }
      });
      list.appendChild(b);
    });
    box.appendChild(list);
    if (started) h.focus({ preventScroll: true });
  }

  function compute() {
    var s = D.base, cap = 100, plus = [], minus = [], nores = false;
    answers.forEach(function (ai, qi) {
      var a = Q[qi].a[ai];
      s += a.p;
      if (a.cap) cap = Math.min(cap, a.cap);
      if (a.noresidence) nores = true;
      if (a.plus) plus.push(a.plus[L === "en" ? 1 : 0]);
      if (a.minus) minus.push(a.minus[L === "en" ? 1 : 0]);
    });
    s = Math.max(5, Math.min(95, Math.min(cap, s)));
    var lvl = "low";
    for (var i = 0; i < D.levels.length; i++) { if (s >= D.levels[i][0]) { lvl = D.levels[i][1]; break; } }
    return { score: s, level: lvl, plus: plus, minus: minus, nores: nores };
  }

  function showResult() {
    var r = compute(), R = D.results[r.level][L];
    box.hidden = true; res.hidden = false; sum.innerHTML = "";
    var head = el("div", "quiz-res-top");
    var sc = el("div", "quiz-score lvl-" + r.level);
    sc.appendChild(el("b", null, String(r.score))); sc.appendChild(el("small", null, T.score));
    head.appendChild(sc);
    var hd = el("div");
    var h = el("h3", "quiz-res-h", R[0]); h.tabIndex = -1;
    hd.appendChild(h); hd.appendChild(el("p", null, R[1]));
    head.appendChild(hd); sum.appendChild(head);

    var meter = el("div", "quiz-meter"), mk = el("span", "quiz-mark lvl-" + r.level);
    mk.style.left = r.score + "%"; meter.appendChild(mk); sum.appendChild(meter);
    var sc2 = el("div", "quiz-scale");
    T.scale.forEach(function (t) { sc2.appendChild(el("span", null, t)); });
    sum.appendChild(sc2);

    if (r.nores) sum.appendChild(el("p", "quiz-warn", T.noresidence));

    var cols = el("div", "quiz-factors");
    [[T.plus, r.plus, T.none_plus, false], [T.minus, r.minus, T.none_minus, true]].forEach(function (c) {
      var d = el("div");
      d.appendChild(el("h4", null, c[0]));
      if (c[1].length) {
        var ul = el("ul", "checks" + (c[3] ? " x" : ""));
        c[1].slice(0, 5).forEach(function (t) { ul.appendChild(el("li", null, t)); });
        d.appendChild(ul);
      } else d.appendChild(el("p", "quiz-none", c[2]));
      cols.appendChild(d);
    });
    sum.appendChild(cols);
    sum.appendChild(el("p", "quiz-fine", T.note));
    var again = el("button", "btn btn-ghost btn-sm", T.again);
    again.type = "button";
    again.addEventListener("click", function () { answers = []; step = 0; res.hidden = true; box.hidden = false; showQuestion(); root.scrollIntoView({ behavior: "smooth" }); });
    sum.appendChild(again);

    // ответы — менеджеру вместе с заявкой (по-русски, чтобы в CRM было одинаково)
    var lines = ["Тест на шансы визы США: " + r.score + "/100, " + D.results[r.level].ru[0]];
    answers.forEach(function (ai, qi) { lines.push((qi + 1) + ". " + Q[qi].ru + ": " + Q[qi].a[ai].ru); });
    var msg = res.querySelector("input[name=message]");
    if (msg) msg.value = lines.join("\n");

    root.scrollIntoView({ behavior: "smooth", block: "start" });
    h.focus({ preventScroll: true });
  }

  var started = false;
  showQuestion();
  started = true;
})();
