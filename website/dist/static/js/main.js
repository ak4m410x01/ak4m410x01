/* Abdullah Kamal — portfolio SPA runtime (no dependencies) */
(() => {
  "use strict";
  const root = document.documentElement;
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];
  let cleanups = [];

  /* ---------------- theme ---------------- */
  const setTheme = (t) => {
    root.dataset.theme = t;
    try { localStorage.setItem("theme", t); } catch (_) {}
  };
  const toggleTheme = () => {
    const next = root.dataset.theme === "dark" ? "light" : "dark";
    if (document.startViewTransition && !reduce) document.startViewTransition(() => setTheme(next));
    else setTheme(next);
  };
  matchMedia("(prefers-color-scheme: light)").addEventListener("change", (ev) => {
    try { if (localStorage.getItem("theme")) return; } catch (_) {}
    root.dataset.theme = ev.matches ? "light" : "dark";
  });

  /* ---------------- SPA language switch ---------------- */
  const pageCache = new Map();
  const fetchPage = (url) => {
    if (!pageCache.has(url)) {
      pageCache.set(url, fetch(url, { credentials: "same-origin" }).then((r) => {
        if (!r.ok) throw new Error(r.status);
        return r.text();
      }).catch((err) => { pageCache.delete(url); throw err; }));
    }
    return pageCache.get(url);
  };

  const swapTo = async (url, push) => {
    const html = await fetchPage(url);
    const doc = new DOMParser().parseFromString(html, "text/html");
    const scrollKey = currentSection();
    const apply = () => {
      if (push) history.pushState({ spa: true }, "", url);
      const theme = root.dataset.theme;
      root.lang = doc.documentElement.lang;
      root.dir = doc.documentElement.dir;
      root.dataset.theme = theme;
      document.title = doc.title;
      ["description", "keywords"].forEach((n) => {
        const a = $(`meta[name="${n}"]`), b = $(`meta[name="${n}"]`, doc);
        if (a && b) a.content = b.content;
      });
      // re-point URL-relative head links (icons, manifest, canonical) at the new page's values
      ["canonical", "icon", "apple-touch-icon", "manifest", "sitemap"].forEach((rel) => {
        const a = $(`link[rel="${rel}"]`), b = $(`link[rel="${rel}"]`, doc);
        if (a && b) a.setAttribute("href", b.getAttribute("href"));
      });
      document.body.replaceWith(document.adoptNode(doc.body));
      init();
      const target = scrollKey && document.getElementById(scrollKey);
      if (target && scrollKey !== "home") target.scrollIntoView({ behavior: "instant", block: "start" });
      else window.scrollTo({ top: 0, behavior: "instant" });
    };
    if (document.startViewTransition && !reduce) await document.startViewTransition(apply).finished.catch(() => {});
    else apply();
  };

  const currentSection = () => {
    let id = "home";
    for (const s of $$("main section[id]")) if (s.getBoundingClientRect().top <= window.innerHeight * 0.35) id = s.id;
    return id;
  };

  window.addEventListener("popstate", () => {
    swapTo(location.href, false).catch(() => location.reload());
  });

  /* ---------------- global delegated events ---------------- */
  document.addEventListener("click", (ev) => {
    const t = ev.target.closest("a, button");
    if (!t) return;

    if (t.matches("[data-theme-toggle]")) return toggleTheme();

    if (t.matches("[data-lang-switch]")) {
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey || location.protocol === "file:") return;
      ev.preventDefault();
      swapTo(t.href, true).catch(() => { location.href = t.href; });
      return;
    }

    if (t.matches("[data-menu]")) {
      const bar = $("[data-nav-bar]");
      const open = bar.classList.toggle("open");
      t.setAttribute("aria-expanded", String(open));
      return;
    }

    if (t.matches("[data-top]")) return window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });

    if (t.matches("[data-copy]")) {
      const text = t.dataset.copy;
      const done = () => toast($("[data-toast]").dataset.msg);
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, () => { location.href = "mailto:" + text; });
      else location.href = "mailto:" + text;
      return;
    }

    if (t.matches("[data-filter]")) return filterProjects(t);

    // close mobile menu after picking a link
    if (t.closest("#nav-links")) {
      const bar = $("[data-nav-bar]");
      bar.classList.remove("open");
      $("[data-menu]")?.setAttribute("aria-expanded", "false");
    }
  });

  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") {
      const bar = $("[data-nav-bar]");
      if (bar?.classList.contains("open")) {
        bar.classList.remove("open");
        $("[data-menu]")?.setAttribute("aria-expanded", "false");
      }
    }
  });

  document.addEventListener("input", (ev) => {
    if (ev.target.matches("[data-skill-filter]")) filterSkills(ev.target.value);
  });

  document.addEventListener("submit", (ev) => {
    const form = ev.target.closest("[data-contact-form]");
    if (!form) return;
    ev.preventDefault();
    const status = form.querySelector("[data-form-status]");
    const data = new FormData(form);
    const name = String(data.get("name") || "").trim();
    const email = String(data.get("email") || "").trim();
    const subject = String(data.get("subject") || "").trim();
    const message = String(data.get("message") || "").trim();
    const validEmail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    if (!name || !validEmail || !subject || !message) {
      if (status) {
        status.textContent = form.dataset.error || "Please fill in all fields with a valid email.";
        status.className = "form-status err";
      }
      form.reportValidity();
      return;
    }
    const body = `Name: ${name}\nEmail: ${email}\n\n${message}`;
    const mailto = `mailto:abdullah.kamal0x01@gmail.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    if (status) {
      status.textContent = form.dataset.sending || "Opening your mail app...";
      status.className = "form-status ok";
    }
    window.location.href = mailto;
    setTimeout(() => {
      if (status) {
        status.textContent = form.dataset.success || "Your mail app should open with the message ready to send.";
        status.className = "form-status ok";
      }
      form.reset();
      const subjectInput = form.querySelector('[name="subject"]');
      if (subjectInput) subjectInput.value = form.dataset.subjectDefault || subject;
    }, 400);
  });

  // spotlight hover — CSS reads --mx/--my
  document.addEventListener("pointermove", (ev) => {
    const el = ev.target.closest?.(".spotlight");
    if (!el) return;
    const r = el.getBoundingClientRect();
    el.style.setProperty("--mx", `${ev.clientX - r.left}px`);
    el.style.setProperty("--my", `${ev.clientY - r.top}px`);
  }, { passive: true });

  // prefetch the other language on intent, so the switch is instant
  ["pointerenter", "focusin", "touchstart"].forEach((type) =>
    document.addEventListener(type, (ev) => {
      const a = ev.target.closest?.("[data-lang-switch]");
      if (a && location.protocol !== "file:") fetchPage(a.href).catch(() => {});
    }, { passive: true, capture: true }));

  /* ---------------- scroll-driven UI ---------------- */
  let ticking = false;
  const onScroll = () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      ticking = false;
      const y = window.scrollY;
      const max = document.documentElement.scrollHeight - window.innerHeight;
      $(".progress")?.style.setProperty("--p", max > 0 ? (y / max).toFixed(4) : 0);
      $("[data-nav-bar]")?.classList.toggle("scrolled", y > 10);
      $("[data-top]")?.classList.toggle("show", y > window.innerHeight * 0.8);
      // safety net: anything already scrolled past (anchor jumps, fast flings) must be visible
      const fold = window.innerHeight * 0.95;
      $$(".reveal:not(.in)").forEach((el) => { if (el.getBoundingClientRect().top < fold) el.classList.add("in"); });
      const tl = $(".timeline");
      if (tl) {
        const r = tl.getBoundingClientRect();
        const p = Math.min(1, Math.max(0, (window.innerHeight * 0.7 - r.top) / r.height));
        tl.style.setProperty("--tl", p.toFixed(3));
      }
    });
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll, { passive: true });

  /* ---------------- per-page features ---------------- */
  function toast(msg) {
    const el = $("[data-toast]");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toast.t);
    toast.t = setTimeout(() => el.classList.remove("show"), 2200);
  }

  function filterProjects(btn) {
    const f = btn.dataset.filter;
    $$("[data-filter]").forEach((b) => {
      const on = b === btn;
      b.classList.toggle("active", on);
      b.setAttribute("aria-pressed", String(on));
    });
    const run = () => $$(".project").forEach((card) => {
      const show = f === "*" || card.dataset.tags.split("|").includes(f);
      card.classList.toggle("hide", !show);
      if (show) card.classList.add("in");
    });
    if (document.startViewTransition && !reduce) document.startViewTransition(run);
    else run();
  }

  function filterSkills(q) {
    const box = $(".all-skills");
    if (!box) return;
    q = q.trim().toLowerCase();
    box.classList.toggle("filtering", q.length > 0);
    $$(".group", box).forEach((g) => {
      let any = false;
      $$(".chips li", g).forEach((li) => {
        const hit = q && li.textContent.toLowerCase().includes(q);
        li.classList.toggle("hit", !!hit);
        any = any || hit;
      });
      g.classList.toggle("none", q.length > 0 && !any);
    });
  }

  function reveal() {
    const els = $$(".reveal");
    // stagger siblings for a smooth cascade
    const groups = new Map();
    els.forEach((el) => {
      const p = el.parentElement;
      const i = groups.get(p) || 0;
      groups.set(p, i + 1);
      el.style.setProperty("--d", `${Math.min(i, 8) * 70}ms`);
    });
    if (reduce || !("IntersectionObserver" in window)) {
      els.forEach((el) => el.classList.add("in"));
      return;
    }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        en.target.classList.add("in");
        io.unobserve(en.target);
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    els.forEach((el) => io.observe(el));
    cleanups.push(() => io.disconnect());
  }

  function counters() {
    const fmt = (n, dec, lang) => n.toLocaleString(lang === "ar" ? "en-US" : "en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec });
    const els = $$("[data-count]");
    const run = (el) => {
      const to = parseFloat(el.dataset.count), dec = +el.dataset.decimals || 0;
      const pre = el.dataset.prefix || "", suf = el.dataset.suffix || "";
      if (reduce) { el.textContent = pre + fmt(to, dec) + suf; return; }
      const t0 = performance.now(), dur = 1600;
      const step = (t) => {
        const k = Math.min(1, (t - t0) / dur);
        const eased = 1 - Math.pow(1 - k, 4);
        el.textContent = pre + fmt(to * eased, dec) + suf;
        if (k < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };
    if (!("IntersectionObserver" in window)) return els.forEach(run);
    const io = new IntersectionObserver((entries) => entries.forEach((en) => {
      if (en.isIntersecting) { run(en.target); io.unobserve(en.target); }
    }), { threshold: 0.4 });
    els.forEach((el) => io.observe(el));
    cleanups.push(() => io.disconnect());
  }

  function typing() {
    const el = $(".type[data-words]");
    if (!el || reduce) return;
    let words;
    try { words = JSON.parse(el.dataset.words); } catch (_) { return; }
    let w = 0, i = words[0].length, del = true, timer;
    const tick = () => {
      const word = words[w];
      i += del ? -1 : 1;
      el.textContent = word.slice(0, i);
      let wait = del ? 28 : 55;
      if (!del && i === word.length) { del = true; wait = 1900; }
      else if (del && i === 0) { del = false; w = (w + 1) % words.length; wait = 350; }
      timer = setTimeout(tick, wait);
    };
    timer = setTimeout(tick, 2200);
    cleanups.push(() => clearTimeout(timer));
  }

  function activeNav() {
    const links = new Map($$("[data-nav]").map((a) => [a.dataset.nav, a]));
    if (!("IntersectionObserver" in window) || !links.size) return;
    const io = new IntersectionObserver((entries) => entries.forEach((en) => {
      if (!en.isIntersecting) return;
      links.forEach((a, k) => a.classList.toggle("active", k === en.target.id));
    }), { rootMargin: "-45% 0px -50% 0px" });
    $$("main section[id]").forEach((s) => io.observe(s));
    cleanups.push(() => io.disconnect());
  }

  function magnetic() {
    if (reduce || !matchMedia("(hover: hover)").matches) return;
    $$(".magnetic").forEach((b) => {
      const move = (ev) => {
        const r = b.getBoundingClientRect();
        const x = (ev.clientX - r.left - r.width / 2) * 0.18, y = (ev.clientY - r.top - r.height / 2) * 0.25;
        b.style.transform = `translate(${x}px, ${y}px)`;
      };
      const leave = () => { b.style.transform = ""; };
      b.addEventListener("pointermove", move);
      b.addEventListener("pointerleave", leave);
    });
  }

  function init() {
    cleanups.forEach((fn) => fn());
    cleanups = [];
    root.classList.add("js");
    window.__ak = 1;
    reveal();
    counters();
    typing();
    activeNav();
    magnetic();
    onScroll();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
