// Maxis Visa — терминал BEG
(function () {
  // Заявки уходят в CRM (/api/lead). Если сервер недоступен — открывается WhatsApp с готовым сообщением.
  var FORM_ENDPOINT = "/api/lead";
  var WA = document.body.getAttribute("data-wa") || "";
  var EN = document.documentElement.lang === "en";

  function tick() {
    var t;
    try { t = new Intl.DateTimeFormat("ru-RU", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Belgrade" }).format(new Date()); }
    catch (e) { var d = new Date(); t = ("0" + d.getHours()).slice(-2) + ":" + ("0" + d.getMinutes()).slice(-2); }
    document.querySelectorAll(".js-clock").forEach(function (el) { el.textContent = t; });
  }
  tick(); setInterval(tick, 15000);

  var burger = document.querySelector(".burger"), mnav = document.querySelector(".mobile-nav");
  if (burger && mnav) {
    burger.addEventListener("click", function () { mnav.classList.toggle("open"); });
    mnav.querySelectorAll("a").forEach(function (a) { a.addEventListener("click", function () { mnav.classList.remove("open"); }); });
  }

  var modal = document.getElementById("thanks");
  function openModal() { if (modal) modal.classList.add("open"); }
  document.querySelectorAll("[data-close]").forEach(function (b) { b.addEventListener("click", function () { modal.classList.remove("open"); }); });
  if (modal) modal.addEventListener("click", function (e) { if (e.target === modal) modal.classList.remove("open"); });

  document.querySelectorAll("form.lead-form").forEach(function (f) {
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var d = new FormData(f);
      var sel = f.querySelector("select[name=visa]"), label = sel && sel.selectedIndex > 0 ? sel.options[sel.selectedIndex].text : "";
      var text = EN
        ? "Request from maxis-visa.com\nName: " + (d.get("name") || "") + "\nPhone: " + (d.get("phone") || "") + "\nService: " + label + "\nPage: " + document.title + (d.get("message") ? "\n\n" + d.get("message") : "")
        : "Заявка с сайта maxis-visa.com\nИмя: " + (d.get("name") || "") + "\nТелефон: " + (d.get("phone") || "") +
          "\nНаправление: " + (d.get("visa") || "") + "\nСтраница: " + document.title + (d.get("message") ? "\n\n" + d.get("message") : "");
      // С английской версии: в CRM приходит русское название направления, а страница помечена [EN] — автоответ будет на английском
      var payload = { name: d.get("name") || "", phone: d.get("phone") || "", visa: d.get("visa") || "", website: d.get("website") || "", message: d.get("message") || "", page: (EN ? "[EN] " : "") + document.title };
      var btn = f.querySelector("button[type=submit]"); if (btn) btn.disabled = true;
      function fallback() { if (WA) { try { window.open("https://wa.me/" + WA + "?text=" + encodeURIComponent(text), "_blank"); } catch (err) {} } }
      fetch(FORM_ENDPOINT, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(payload) })
        .then(function (r) { if (!r.ok) throw new Error(); f.reset(); openModal(); })
        .catch(function () { f.reset(); openModal(); fallback(); })
        .finally(function () { if (btn) btn.disabled = false; });
    });
  });

  var cookie = document.querySelector(".cookie"), ok = false;
  try { ok = localStorage.getItem("mv_cookie") === "1"; } catch (e) {}
  if (cookie && !ok) cookie.classList.add("show");
  var cb = document.querySelector(".cookie button");
  if (cb) cb.addEventListener("click", function () { cookie.classList.remove("show"); try { localStorage.setItem("mv_cookie", "1"); } catch (e) {} });
})();
