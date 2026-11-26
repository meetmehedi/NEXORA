/* NEXORA UI Interactions: Theme toggle, mobile menu, scroll reveal, FAQ, cookie banner, lightbox */
(function () {
  "use strict";

  const THEME_KEY = "nexora-theme";
  const COOKIE_KEY = "nexora-cookie-consent";

  function applyTheme(theme) {
    const root = document.documentElement;
    if (theme === "light") {
      root.classList.remove("dark");
    } else {
      root.classList.add("dark");
    }
    const btns = document.querySelectorAll("[data-theme-toggle]");
    btns.forEach((btn) => {
      const sun = btn.querySelector("[data-icon-sun]");
      const moon = btn.querySelector("[data-icon-moon]");
      if (sun && moon) {
        if (theme === "light") {
          sun.classList.add("hidden");
          moon.classList.remove("hidden");
        } else {
          sun.classList.remove("hidden");
          moon.classList.add("hidden");
        }
      }
      btn.setAttribute("aria-pressed", theme === "light" ? "true" : "false");
    });
  }

  function initTheme() {
    const saved = localStorage.getItem(THEME_KEY) || "dark";
    applyTheme(saved);
    document.querySelectorAll("[data-theme-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const next = document.documentElement.classList.contains("dark") ? "light" : "dark";
        localStorage.setItem(THEME_KEY, next);
        applyTheme(next);
      });
    });
  }

  function initMobileMenu() {
    const toggle = document.getElementById("mobile-menu-toggle");
    const menu = document.getElementById("mobile-menu");
    if (!toggle || !menu) return;

    function closeMenu() {
      menu.classList.add("hidden");
      toggle.setAttribute("aria-expanded", "false");
    }

    toggle.addEventListener("click", () => {
      const isHidden = menu.classList.contains("hidden");
      if (isHidden) {
        menu.classList.remove("hidden");
        toggle.setAttribute("aria-expanded", "true");
      } else {
        closeMenu();
      }
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeMenu();
    });
  }

  function initReveal() {
    const items = document.querySelectorAll(".reveal");
    if (!items.length) return;
    if (!("IntersectionObserver" in window)) {
      items.forEach((el) => el.classList.add("is-visible"));
      return;
    }
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08 }
    );
    items.forEach((el) => observer.observe(el));
  }

  function initFaqAccordions() {
    document.querySelectorAll("[data-faq-trigger]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const targetId = btn.getAttribute("aria-controls");
        const panel = targetId ? document.getElementById(targetId) : null;
        if (!panel) return;
        const expanded = btn.getAttribute("aria-expanded") === "true";
        btn.setAttribute("aria-expanded", expanded ? "false" : "true");
        panel.classList.toggle("hidden", expanded);
        const icon = btn.querySelector("[data-faq-chevron]");
        if (icon) {
          icon.classList.toggle("rotate-180", !expanded);
        }
      });
    });
  }

  function initCookieBanner() {
    const banner = document.getElementById("cookie-banner");
    const acceptBtn = document.getElementById("cookie-accept");
    const dismissBtn = document.getElementById("cookie-dismiss");
    if (!banner) return;

    if (!localStorage.getItem(COOKIE_KEY)) {
      banner.classList.remove("hidden");
    }

    function hide(val) {
      localStorage.setItem(COOKIE_KEY, val);
      banner.classList.add("hidden");
    }

    if (acceptBtn) acceptBtn.addEventListener("click", () => hide("accepted"));
    if (dismissBtn) dismissBtn.addEventListener("click", () => hide("essential"));
  }

  function initGalleryLightbox() {
    const modal = document.getElementById("lightbox-modal");
    const modalImg = document.getElementById("lightbox-image");
    const modalCaption = document.getElementById("lightbox-caption");
    const closeBtn = document.getElementById("lightbox-close");
    if (!modal || !modalImg) return;

    document.querySelectorAll("[data-lightbox-src]").forEach((trigger) => {
      trigger.addEventListener("click", () => {
        modalImg.src = trigger.getAttribute("data-lightbox-src");
        if (modalCaption) {
          modalCaption.textContent = trigger.getAttribute("data-lightbox-caption") || "";
        }
        modal.classList.remove("hidden");
        modal.classList.add("flex");
      });
    });

    function close() {
      modal.classList.add("hidden");
      modal.classList.remove("flex");
      modalImg.src = "";
    }

    if (closeBtn) closeBtn.addEventListener("click", close);
    modal.addEventListener("click", (e) => {
      if (e.target === modal) close();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") close();
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    initMobileMenu();
    initReveal();
    initFaqAccordions();
    initCookieBanner();
    initGalleryLightbox();
  });
})();
