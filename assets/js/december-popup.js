/* December 2026 welcome pop-up. Auto-expires after 31 Dec 2026 23:59 Africa/Lagos. */
(function () {
  var STORAGE_KEY = "osgWelcomeDec2026";
  var EXPIRES = { year: 2026, month: 12, day: 31, hour: 23, minute: 59, second: 59 };

  function lagosParts() {
    var parts = new Intl.DateTimeFormat("en-GB", {
      timeZone: "Africa/Lagos",
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      hourCycle: "h23"
    }).formatToParts(new Date());
    var map = {};
    parts.forEach(function (p) {
      if (p.type !== "literal") map[p.type] = p.value;
    });
    return {
      year: +map.year,
      month: +map.month,
      day: +map.day,
      hour: +map.hour,
      minute: +map.minute,
      second: +map.second
    };
  }

  function stamp(p) {
    return p.year * 1e10 + p.month * 1e8 + p.day * 1e6 + p.hour * 1e4 + p.minute * 1e2 + p.second;
  }

  function shouldShow() {
    try {
      if (sessionStorage.getItem(STORAGE_KEY) === "1") return false;
    } catch (e) {}
    return stamp(lagosParts()) <= stamp(EXPIRES);
  }

  if (!shouldShow()) return;

  var css = [
    "#osg-dec-popup{position:fixed;inset:0;z-index:9999;display:flex;align-items:center;justify-content:center;",
    "padding:1.25rem;background:rgba(13,27,62,.78);opacity:0;visibility:hidden;",
    "transition:opacity .28s ease,visibility .28s ease}",
    "#osg-dec-popup.is-open{opacity:1;visibility:visible}",
    "#osg-dec-popup .osg-dec-dialog{position:relative;width:min(90vw,90vh,640px);max-width:90vw;max-height:90vh;",
    "border-radius:16px;overflow:hidden;background:#0D1B3E;box-shadow:0 24px 60px rgba(0,0,0,.45);",
    "transform:translateY(8px) scale(.98);transition:transform .28s ease}",
    "#osg-dec-popup.is-open .osg-dec-dialog{transform:none}",
    "#osg-dec-popup picture,#osg-dec-popup img{display:block;width:100%;height:auto;max-height:90vh;",
    "aspect-ratio:1/1;object-fit:contain;background:#0D1B3E}",
    "#osg-dec-popup .osg-dec-close{position:absolute;top:.55rem;right:.55rem;width:40px;height:40px;",
    "border:0;border-radius:50%;background:#0D1B3E;color:#C9A84C;cursor:pointer;z-index:2;",
    "display:flex;align-items:center;justify-content:center;padding:0;",
    "box-shadow:0 2px 8px rgba(0,0,0,.35)}",
    "#osg-dec-popup .osg-dec-close:hover,#osg-dec-popup .osg-dec-close:focus-visible{",
    "background:#C9A84C;color:#0D1B3E;outline:2px solid #FAFAF7;outline-offset:2px}",
    "body.osg-dec-locked{overflow:hidden}",
    "@media (prefers-reduced-motion:reduce){",
    "#osg-dec-popup,#osg-dec-popup .osg-dec-dialog{transition:none}",
    "#osg-dec-popup .osg-dec-dialog{transform:none}}"
  ].join("");

  var style = document.createElement("style");
  style.textContent = css;
  document.head.appendChild(style);

  var overlay = document.createElement("div");
  overlay.id = "osg-dec-popup";
  overlay.setAttribute("role", "dialog");
  overlay.setAttribute("aria-modal", "true");
  overlay.setAttribute("aria-labelledby", "osg-dec-title");
  overlay.innerHTML =
    '<div class="osg-dec-dialog">' +
      '<button type="button" class="osg-dec-close" aria-label="Close">' +
        '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" focusable="false">' +
          '<path fill="currentColor" d="M3.2 3.2a.85.85 0 0 1 1.2 0L8 6.8l3.6-3.6a.85.85 0 1 1 1.2 1.2L9.2 8l3.6 3.6a.85.85 0 1 1-1.2 1.2L8 9.2l-3.6 3.6a.85.85 0 1 1-1.2-1.2L6.8 8 3.2 4.4a.85.85 0 0 1 0-1.2z"/>' +
        "</svg>" +
      "</button>" +
      '<h2 id="osg-dec-title" class="visually-hidden" style="position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0">Welcome to December</h2>' +
      "<picture>" +
        '<source type="image/webp" srcset="/assets/img/welcome-december.webp">' +
        '<img src="/assets/img/welcome-december.jpg" width="1024" height="1024" alt="Welcome to December - Happy New Month from Oludele Samson Gbenro">' +
      "</picture>" +
    "</div>";

  function mount() {
    document.body.appendChild(overlay);
    document.body.classList.add("osg-dec-locked");
    var closeBtn = overlay.querySelector(".osg-dec-close");
    var lastFocus = document.activeElement;

    function close() {
      try { sessionStorage.setItem(STORAGE_KEY, "1"); } catch (e) {}
      overlay.classList.remove("is-open");
      document.body.classList.remove("osg-dec-locked");
      document.removeEventListener("keydown", onKey);
      var done = false;
      function cleanup() {
        if (done) return;
        done = true;
        if (overlay.parentNode) overlay.parentNode.removeChild(overlay);
        if (lastFocus && typeof lastFocus.focus === "function") lastFocus.focus();
      }
      overlay.addEventListener("transitionend", cleanup);
      setTimeout(cleanup, 320);
    }

    function onKey(e) {
      if (e.key === "Escape") {
        e.preventDefault();
        close();
        return;
      }
      if (e.key !== "Tab") return;
      e.preventDefault();
      closeBtn.focus();
    }

    overlay.addEventListener("click", function (e) {
      if (e.target === overlay) close();
    });
    closeBtn.addEventListener("click", close);
    document.addEventListener("keydown", onKey);

    requestAnimationFrame(function () {
      overlay.classList.add("is-open");
      closeBtn.focus();
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
