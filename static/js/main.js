/* NEXORA UI Interactions: Theme toggle, mobile menu, scroll reveal, FAQ, cookie banner, lightbox */
(function () {
  "use strict";

  const THEME_KEY = "nexora-theme";
  const COOKIE_KEY = "nexora-cookie-consent";
  const REDUCED_MOTION = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const EASE_OUT = "cubic-bezier(0.22, 1, 0.36, 1)";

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
      if (menu.classList.contains("hidden")) return;
      toggle.setAttribute("aria-expanded", "false");
      if (REDUCED_MOTION || !menu.animate) {
        menu.classList.add("hidden");
        return;
      }
      const anim = menu.animate(
        [
          { opacity: 1, transform: "translateY(0)" },
          { opacity: 0, transform: "translateY(-8px)" },
        ],
        { duration: 180, easing: EASE_OUT }
      );
      anim.onfinish = () => menu.classList.add("hidden");
    }

    function openMenu() {
      menu.classList.remove("hidden");
      toggle.setAttribute("aria-expanded", "true");
      if (!REDUCED_MOTION && menu.animate) {
        menu.animate(
          [
            { opacity: 0, transform: "translateY(-8px)" },
            { opacity: 1, transform: "translateY(0)" },
          ],
          { duration: 220, easing: EASE_OUT }
        );
      }
    }

    toggle.addEventListener("click", () => {
      if (menu.classList.contains("hidden")) {
        openMenu();
      } else {
        closeMenu();
      }
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeMenu();
    });
  }

  function initReveal(root = document) {
    if (window.__nexoraMotionActive) return;
    const items = root.querySelectorAll(".reveal:not(.is-visible)");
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

        const icon = btn.querySelector("[data-faq-chevron]");
        if (icon) {
          icon.classList.toggle("rotate-180", !expanded);
        }

        if (REDUCED_MOTION || !panel.animate) {
          panel.classList.toggle("hidden", expanded);
          return;
        }

        if (expanded) {
          const startHeight = panel.scrollHeight;
          panel.style.overflow = "hidden";
          const anim = panel.animate(
            [
              { height: `${startHeight}px`, opacity: 1 },
              { height: "0px", opacity: 0 },
            ],
            { duration: 220, easing: EASE_OUT }
          );
          anim.onfinish = () => {
            panel.classList.add("hidden");
            panel.style.overflow = "";
          };
        } else {
          panel.classList.remove("hidden");
          const endHeight = panel.scrollHeight;
          panel.style.overflow = "hidden";
          const anim = panel.animate(
            [
              { height: "0px", opacity: 0 },
              { height: `${endHeight}px`, opacity: 1 },
            ],
            { duration: 260, easing: EASE_OUT }
          );
          anim.onfinish = () => {
            panel.style.overflow = "";
          };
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
      if (!REDUCED_MOTION && banner.animate) {
        banner.animate(
          [
            { opacity: 0, transform: "translateY(20px)" },
            { opacity: 1, transform: "translateY(0)" },
          ],
          { duration: 320, delay: 400, easing: EASE_OUT, fill: "backwards" }
        );
      }
    }

    function hide(val) {
      localStorage.setItem(COOKIE_KEY, val);
      if (REDUCED_MOTION || !banner.animate) {
        banner.classList.add("hidden");
        return;
      }
      const anim = banner.animate(
        [
          { opacity: 1, transform: "translateY(0)" },
          { opacity: 0, transform: "translateY(16px)" },
        ],
        { duration: 200, easing: EASE_OUT }
      );
      anim.onfinish = () => banner.classList.add("hidden");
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

    const dialogContent = modal.firstElementChild;

    document.querySelectorAll("[data-lightbox-src]").forEach((trigger) => {
      trigger.addEventListener("click", () => {
        modalImg.src = trigger.getAttribute("data-lightbox-src");
        if (modalCaption) {
          modalCaption.textContent = trigger.getAttribute("data-lightbox-caption") || "";
        }
        modal.classList.remove("hidden");
        modal.classList.add("flex");
        if (!REDUCED_MOTION && modal.animate) {
          modal.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: "ease-out" });
          if (dialogContent && dialogContent.animate) {
            dialogContent.animate(
              [
                { opacity: 0, transform: "scale(0.95) translateY(8px)" },
                { opacity: 1, transform: "scale(1) translateY(0)" },
              ],
              { duration: 260, easing: EASE_OUT }
            );
          }
        }
      });
    });

    function close() {
      if (modal.classList.contains("hidden")) return;
      if (REDUCED_MOTION || !modal.animate) {
        modal.classList.add("hidden");
        modal.classList.remove("flex");
        modalImg.src = "";
        return;
      }
      const anim = modal.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 160, easing: "ease-in" });
      anim.onfinish = () => {
        modal.classList.add("hidden");
        modal.classList.remove("flex");
        modalImg.src = "";
      };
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

    document.body.addEventListener("htmx:afterSwap", (evt) => {
      if (evt.detail && evt.detail.target) {
        initReveal(evt.detail.target);
      }
    });
  });
})();
