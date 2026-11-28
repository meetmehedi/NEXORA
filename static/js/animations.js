/* NEXORA Self-Contained UI/UX Animation Controller */
(function () {
  "use strict";

  const REDUCED_MOTION = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const EASE_OUT = "cubic-bezier(0.22, 1, 0.36, 1)";

  // Mark active immediately so main.js fallback observer doesn't duplicate work
  window.__nexoraMotionActive = true;

  function initScrollProgress() {
    const bar = document.getElementById("scroll-progress");
    if (!bar || REDUCED_MOTION) return;

    let ticking = false;
    function update() {
      const doc = document.documentElement;
      const maxScroll = doc.scrollHeight - window.innerHeight;
      const progress = maxScroll > 0 ? Math.min(1, Math.max(0, window.scrollY / maxScroll)) : 0;
      bar.style.transform = `scaleX(${progress})`;
      ticking = false;
    }

    window.addEventListener(
      "scroll",
      () => {
        if (!ticking) {
          requestAnimationFrame(update);
          ticking = true;
        }
      },
      { passive: true }
    );
    update();
  }

  function initHeroSpotlight() {
    if (REDUCED_MOTION) return;
    const hero = document.querySelector(".hero-section");
    if (!hero) return;

    hero.addEventListener(
      "pointermove",
      (e) => {
        const rect = hero.getBoundingClientRect();
        hero.style.setProperty("--spot-x", `${e.clientX - rect.left}px`);
        hero.style.setProperty("--spot-y", `${e.clientY - rect.top}px`);
      },
      { passive: true }
    );
  }

  function initCardSpotlights(root = document) {
    if (REDUCED_MOTION) return;
    root.querySelectorAll(".nexora-card-hover").forEach((card) => {
      if (card.dataset.spotlightBound) return;
      card.dataset.spotlightBound = "1";
      card.addEventListener(
        "pointermove",
        (e) => {
          const rect = card.getBoundingClientRect();
          card.style.setProperty("--card-x", `${e.clientX - rect.left}px`);
          card.style.setProperty("--card-y", `${e.clientY - rect.top}px`);
        },
        { passive: true }
      );
    });
  }

  function revealGroup(items) {
    items.forEach((el, idx) => {
      if (el.classList.contains("is-visible")) return;
      el.style.transitionDelay = `${Math.min(idx * 70, 420)}ms`;
      el.classList.add("is-visible");
    });
  }

  function initStaggeredReveals(root = document) {
    const items = root.querySelectorAll(".reveal:not([data-reveal-bound])");
    if (!items.length) return;

    if (REDUCED_MOTION || !("IntersectionObserver" in window)) {
      items.forEach((el) => el.classList.add("is-visible"));
      return;
    }

    const groups = new Map();
    items.forEach((el) => {
      el.dataset.revealBound = "1";
      const parent = el.parentElement || el;
      if (!groups.has(parent)) groups.set(parent, []);
      groups.get(parent).push(el);
    });

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const target = entry.target;
          const groupItems = groups.get(target);
          if (groupItems) {
            revealGroup(groupItems);
          } else {
            target.classList.add("is-visible");
          }
          observer.unobserve(target);
        });
      },
      { threshold: 0.08, rootMargin: "0px 0px -40px 0px" }
    );

    groups.forEach((groupItems, parent) => {
      if (groupItems.length > 1) {
        observer.observe(parent);
      } else {
        observer.observe(groupItems[0]);
      }
    });
  }

  function initDottedGlobe() {
    const canvas = document.getElementById("nexora-globe");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    let width = 0;
    let height = 0;
    let radius = 0;

    function resize() {
      const rect = canvas.getBoundingClientRect();
      width = rect.width;
      height = rect.height;
      canvas.width = width * dpr;
      canvas.height = height * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      radius = Math.min(width * 0.42, height * 0.85, 290);
    }

    resize();
    window.addEventListener("resize", resize, { passive: true });

    // Fibonacci sphere points with deterministic cluster weighting
    const TOTAL_DOTS = 520;
    const points = [];
    const goldenAngle = Math.PI * (3 - Math.sqrt(5));
    for (let i = 0; i < TOTAL_DOTS; i++) {
      const y = 1 - (i / (TOTAL_DOTS - 1)) * 2;
      const r = Math.sqrt(1 - y * y);
      const theta = goldenAngle * i;
      const x = Math.cos(theta) * r;
      const z = Math.sin(theta) * r;
      // Pseudo-continent clustering so dots form recognizable landmasses
      const cluster =
        Math.sin(x * 3.2 + 0.6) * Math.cos(y * 2.8) +
        Math.sin(z * 2.7 - 0.4) * 0.6;
      const isHub = i % 37 === 0;
      if (cluster > -0.15 || isHub) {
        points.push({ x, y, z, isHub, phase: i * 0.35 });
      }
    }

    let angleY = 0;
    let pointerTiltX = 0;
    let isVisible = true;

    canvas.addEventListener(
      "pointermove",
      (e) => {
        const rect = canvas.getBoundingClientRect();
        const ny = (e.clientY - rect.top) / rect.height - 0.5;
        pointerTiltX = ny * 0.35;
      },
      { passive: true }
    );

    if ("IntersectionObserver" in window) {
      const visObserver = new IntersectionObserver(
        (entries) => {
          isVisible = entries[0].isIntersecting;
        },
        { threshold: 0.05 }
      );
      visObserver.observe(canvas);
    }

    let time = 0;
    function render() {
      if (isVisible) {
        ctx.clearRect(0, 0, width, height);
        const cx = width / 2;
        const cy = height * 0.92;
        const tiltX = 0.25 + pointerTiltX;
        const cosX = Math.cos(tiltX);
        const sinX = Math.sin(tiltX);
        const cosY = Math.cos(angleY);
        const sinY = Math.sin(angleY);

        // Subtle sphere rim
        const rimGrad = ctx.createRadialGradient(cx, cy, radius * 0.72, cx, cy, radius * 1.04);
        rimGrad.addColorStop(0, "rgba(99, 102, 241, 0)");
        rimGrad.addColorStop(0.82, "rgba(99, 102, 241, 0.10)");
        rimGrad.addColorStop(0.96, "rgba(56, 189, 248, 0.24)");
        rimGrad.addColorStop(1, "rgba(245, 158, 11, 0)");
        ctx.fillStyle = rimGrad;
        ctx.beginPath();
        ctx.arc(cx, cy, radius * 1.04, Math.PI, 0);
        ctx.fill();

        for (let i = 0; i < points.length; i++) {
          const p = points[i];
          const x1 = p.x * cosY - p.z * sinY;
          const z1 = p.z * cosY + p.x * sinY;
          const y2 = p.y * cosX - z1 * sinX;
          const z2 = z1 * cosX + p.y * sinX;

          if (z2 < -0.15) continue;

          const px = cx + x1 * radius;
          const py = cy + y2 * radius;
          if (py > height + 8) continue;

          const depth = Math.max(0.15, (z2 + 1) / 2);
          if (p.isHub) {
            const pulse = 0.65 + 0.35 * Math.sin(time * 2.5 + p.phase);
            ctx.fillStyle = i % 2 === 0
              ? `rgba(56, 189, 248, ${depth * pulse})`
              : `rgba(245, 158, 11, ${depth * pulse})`;
            ctx.beginPath();
            ctx.arc(px, py, 2.8 * depth + 0.8, 0, Math.PI * 2);
            ctx.fill();
          } else {
            ctx.fillStyle = `rgba(203, 213, 225, ${depth * 0.72})`;
            ctx.beginPath();
            ctx.arc(px, py, 1.5 * depth + 0.4, 0, Math.PI * 2);
            ctx.fill();
          }
        }

        if (!REDUCED_MOTION) {
          angleY += 0.0032;
          time += 0.016;
        }
      }
      requestAnimationFrame(render);
    }

    requestAnimationFrame(render);
  }

  function initInteractiveRealm() {
    const promptEl = document.getElementById("realm-prompt-text");
    const tagEl = document.getElementById("realm-active-tag");
    const buttons = document.querySelectorAll("[data-realm-btn]");
    if (!promptEl || !buttons.length) return;

    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        buttons.forEach((b) => {
          b.classList.remove("border-indigo-500/60", "bg-indigo-500/10");
        });
        btn.classList.add("border-indigo-500/60", "bg-indigo-500/10");
        const nextPrompt = btn.getAttribute("data-realm-prompt");
        const nextTag = btn.getAttribute("data-realm-tag");
        if (tagEl && nextTag) tagEl.textContent = nextTag;
        if (nextPrompt) {
          promptEl.style.opacity = "0";
          setTimeout(() => {
            promptEl.textContent = nextPrompt;
            promptEl.style.opacity = "1";
          }, 140);
        }
      });
    });
  }

  function boot() {
    initScrollProgress();
    initHeroSpotlight();
    initCardSpotlights(document);
    initStaggeredReveals(document);
    initDottedGlobe();
    initInteractiveRealm();

    document.body.addEventListener("htmx:afterSwap", (evt) => {
      if (evt.detail && evt.detail.target) {
        initCardSpotlights(evt.detail.target);
        initStaggeredReveals(evt.detail.target);
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
