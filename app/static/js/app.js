/* Progressive enhancement: the site works without JavaScript; this adds speed and feedback. */
(function () {
  "use strict";
  document.documentElement.classList.add("js");

  var csrfMeta = document.querySelector('meta[name="csrf-token"]');
  var csrfToken = csrfMeta ? csrfMeta.content : "";

  /* ---------- Mobile navigation toggle ---------- */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) {
        nav.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });
  }

  /* ---------- Toast notification ---------- */
  function toast(message) {
    var el = document.createElement("div");
    el.className = "toast";
    el.setAttribute("role", "status");
    el.textContent = message;
    document.body.appendChild(el);
    setTimeout(function () { el.remove(); }, 2500);
  }

  /* ---------- Confirm destructive actions ---------- */
  document.addEventListener("submit", function (e) {
    var msg = e.target.getAttribute && e.target.getAttribute("data-confirm");
    if (msg && !window.confirm(msg)) { e.preventDefault(); }
  });

  /* ---------- Add to order without a page reload (fetch API) ---------- */
  document.querySelectorAll("form.add-form").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (!window.fetch) { return; }
      e.preventDefault();
      var btn = form.querySelector("button");
      btn.disabled = true;
      fetch(form.action, {
        method: "POST",
        headers: { "X-CSRFToken": csrfToken, "X-Requested-With": "fetch" },
        credentials: "same-origin"
      })
        .then(function (r) { return r.json(); })
        .then(function (data) {
          if (!data.ok) { throw new Error(data.error || "Could not add item"); }
          var badge = document.getElementById("cart-count");
          badge.textContent = data.count;
          badge.hidden = false;
          toast("Added " + data.name);
        })
        .catch(function () { form.submit(); })
        .finally(function () { btn.disabled = false; });
    });
  });

  /* ---------- Live menu search (client-side filter on top of server filter) ---------- */
  var search = document.getElementById("q");
  var items = document.querySelectorAll(".menu-item");
  if (search && items.length) {
    var counter = document.getElementById("menu-count");
    search.addEventListener("input", function () {
      var term = search.value.trim().toLowerCase();
      var shown = 0;
      items.forEach(function (li) {
        var match = !term || li.textContent.toLowerCase().indexOf(term) !== -1;
        li.classList.toggle("is-hidden", !match);
        if (match) { shown++; }
      });
      document.querySelectorAll(".menu-section").forEach(function (sec) {
        sec.hidden = !sec.querySelector(".menu-item:not(.is-hidden)");
      });
      if (counter) { counter.textContent = "Showing " + shown + " dish" + (shown === 1 ? "" : "es") + "."; }
    });
    var diet = document.getElementById("diet");
    if (diet) { diet.addEventListener("change", function () { diet.form.submit(); }); }
  }

  /* ---------- Checkout: only ask for a table number for eat-in orders ---------- */
  var orderType = document.getElementById("order_type");
  var tableField = document.getElementById("table-field");
  if (orderType && tableField) {
    var sync = function () { tableField.hidden = orderType.value !== "dine_in"; };
    orderType.addEventListener("change", sync);
    sync();
  }

  /* ---------- Reservation form: fetch only the free time slots ---------- */
  var resForm = document.getElementById("reserve-form");
  if (resForm && window.fetch) {
    var dateEl = document.getElementById("date");
    var partyEl = document.getElementById("party_size");
    var timeEl = document.getElementById("time");
    var status = document.getElementById("slot-status");
    var url = resForm.getAttribute("data-availability-url");
    var initial = timeEl.value;
    var allOptions = Array.prototype.map.call(timeEl.options, function (o) { return o.value; });

    var setOptions = function (slots, keep) {
      timeEl.innerHTML = "";
      slots.forEach(function (s) {
        var o = document.createElement("option");
        o.value = o.textContent = s;
        if (s === keep) { o.selected = true; }
        timeEl.appendChild(o);
      });
    };

    var refresh = function () {
      var d = dateEl.value, p = parseInt(partyEl.value, 10);
      if (!d || !p) { return; }
      status.textContent = "Checking availability...";
      fetch(url + "?date=" + encodeURIComponent(d) + "&party=" + p, { credentials: "same-origin" })
        .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, body: j }; }); })
        .then(function (res) {
          if (!res.ok) { status.textContent = res.body.error || "Could not check availability."; setOptions(allOptions, initial); return; }
          var slots = res.body.slots;
          if (!slots.length) {
            status.textContent = "Sorry, we're fully booked for that date and party size. Try another day.";
            setOptions([], null);
          } else {
            status.textContent = slots.length + " time" + (slots.length === 1 ? "" : "s") + " available.";
            setOptions(slots, timeEl.value || initial);
          }
        })
        .catch(function () { status.textContent = "Couldn't check availability - you can still submit and we'll confirm."; setOptions(allOptions, initial); });
    };
    dateEl.addEventListener("change", refresh);
    partyEl.addEventListener("change", refresh);
    if (dateEl.value) { refresh(); }

    resForm.addEventListener("submit", function (e) {
      if (!timeEl.value) { e.preventDefault(); status.textContent = "Please choose a date with available times."; dateEl.focus(); }
    });
  }

  /* ---------- Register form: password strength + match hint ---------- */
  var pw = document.getElementById("password");
  var meter = document.getElementById("pw-strength");
  if (pw && meter) {
    pw.addEventListener("input", function () {
      var v = pw.value, score = 0;
      if (v.length >= 8) { score++; }
      if (/[A-Z]/.test(v) && /[a-z]/.test(v)) { score++; }
      if (/\d/.test(v)) { score++; }
      if (/[^A-Za-z0-9]/.test(v) || v.length >= 14) { score++; }
      meter.textContent = v ? "Password strength: " + ["very weak", "weak", "fair", "good", "strong"][score] : "";
    });
  }
})();
