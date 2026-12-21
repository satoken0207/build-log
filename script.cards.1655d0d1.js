// Top page product cards: tilted small cards straighten on hover, then spin open
// into the big card centred over a dimmed backdrop. Loaded by index.html and en/index.html.
(() => {
  const cards = [...document.querySelectorAll(".pcard")];
  const closeBtn = document.querySelector(".pcard-close");
  if (!cards.length || !closeBtn) return;
  const REDUCE = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const HOVER = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  const T = { straight: 250, grow: REDUCE ? 0 : 900, shrink: REDUCE ? 0 : 450, leave: REDUCE ? 0 : 700 };
  const backdrop = document.createElement("div");
  backdrop.className = "pcard-backdrop";
  document.body.appendChild(backdrop);

  let active = null, state = "idle", timer = 0, pendingClose = false, px = -1, py = -1;
  document.addEventListener("mousemove", (e) => { px = e.clientX; py = e.clientY; }, { passive: true });
  const inside = (el) => { const r = el.getBoundingClientRect(); return px >= r.left && px <= r.right && py >= r.top && py <= r.bottom; };
  const place = (card, r) => { for (const k of ["left", "top", "width", "height"]) card.style[k] = r[k] + "px"; };

  function target(card) {
    const vw = document.documentElement.clientWidth, vh = window.innerHeight;
    const m = vw < 700 ? 14 : 28;
    const w = Math.min(1080, vw - m * 2);
    card.style.setProperty("--big-w", w + "px");
    const h = Math.min(card.querySelector(".pcard-big").offsetHeight, vh - m * 2);
    return { left: (vw - w) / 2, top: (vh - h) / 2, width: w, height: h };
  }
  function placeClose(t) {
    const vw = document.documentElement.clientWidth;
    closeBtn.style.top = Math.max(4, t.top - 16) + "px";
    closeBtn.style.left = Math.min(vw - 44, t.left + t.width - 24) + "px";
  }
  function reset(card) {
    card.classList.remove("is-straight", "is-fixed", "is-open", "is-settled", "is-closing", "is-leaving");
    for (const k of ["left", "top", "width", "height"]) card.style[k] = "";
    card.parentElement.style.height = "";
  }

  function arm(card, via) {
    state = "waiting"; active = card; card.dataset.via = via;
    card.classList.add("is-straight");
    clearTimeout(timer);
    timer = setTimeout(() => open(card), T.straight);
  }
  function open(card) {
    state = "opening"; pendingClose = false;
    const slot = card.parentElement;
    const from = slot.getBoundingClientRect();
    slot.style.height = from.height + "px";
    const to = target(card);
    card.classList.add("is-fixed");
    place(card, from);
    void card.offsetWidth;
    card.classList.add("is-open");
    place(card, to);
    backdrop.classList.add("is-on");
    timer = setTimeout(() => {
      state = "open";
      card.classList.add("is-settled");
      placeClose(to);
      closeBtn.hidden = false;
      if (pendingClose || (card.dataset.via === "hover" && !inside(card))) close();
    }, T.grow);
  }
  function close() {
    const card = active;
    if (!card) return;
    if (state === "opening") { pendingClose = true; return; }
    if (state !== "open") return;
    state = "closing";
    clearTimeout(timer);
    closeBtn.hidden = true;
    card.classList.remove("is-settled");
    card.scrollTop = 0;
    card.classList.add("is-closing");
    card.classList.remove("is-open");
    place(card, card.parentElement.getBoundingClientRect());
    backdrop.classList.remove("is-on");
    timer = setTimeout(() => {
      reset(card);
      card.dataset.cool = HOVER && inside(card) ? "1" : "";
      state = "idle"; active = null;
    }, T.shrink);
  }
  function leave(card, href) {
    clearTimeout(timer);
    state = "leaving"; active = card;
    closeBtn.hidden = true;
    if (REDUCE) { window.location.href = href; return; }
    card.classList.add("is-leaving");
    setTimeout(() => { window.location.href = href; }, T.leave);
  }

  cards.forEach((card) => {
    if (HOVER) {
      card.addEventListener("mouseenter", () => {
        if (card.dataset.cool || state !== "idle") return;
        arm(card, "hover");
      });
      card.addEventListener("mouseleave", () => {
        card.dataset.cool = "";
        if (active !== card) return;
        if (state === "waiting") { clearTimeout(timer); card.classList.remove("is-straight"); state = "idle"; active = null; }
        else if (state === "open") close();
      });
    }
    card.addEventListener("click", (e) => {
      const link = e.target.closest("a[href]");
      if (link && (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)) return;
      if (card.classList.contains("is-open")) {
        if (link) { e.preventDefault(); leave(card, link.href); }
        return;
      }
      if (state === "leaving" || (active && active !== card)) { e.preventDefault(); return; }
      if (HOVER) {
        if (link) { e.preventDefault(); leave(card, link.href); }
        return;
      }
      e.preventDefault();
      if (state === "idle") arm(card, "tap");
    });
  });

  backdrop.addEventListener("click", close);
  closeBtn.addEventListener("click", close);
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });
  window.addEventListener("resize", () => {
    if (state !== "open") return;
    const to = target(active);
    place(active, to);
    placeClose(to);
  });
  window.addEventListener("pageshow", (e) => {
    if (!e.persisted) return;
    clearTimeout(timer);
    cards.forEach((c) => { reset(c); c.dataset.cool = ""; });
    backdrop.classList.remove("is-on");
    closeBtn.hidden = true;
    state = "idle"; active = null; pendingClose = false;
  });
})();
