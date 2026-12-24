/* ===== SEASONAL HERO SLIDER (Christmas 2026): mosaic-tile dissolve between the main banner and the Christmas banners.
   TO TAKE DOWN AFTER THE SEASON: delete this file and its <script> tag. ===== */
(function () {
  var HOLD_MS = 60000;       // time each banner is held, fully visible and crisp (1 minute)
  var TILE_FADE_MS = 750;    // fade of a single tile
  var STAGGER_MS = 950;      // spread of the random tile start times
  var COLS = 12;             // 12 columns x 4 rows: tiles are roughly square on the 2000x600 banner
  var ROWS = 4;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  function init() {
    var slider = document.querySelector(".hero-slider");
    if (!slider || slider.querySelector(".hero-nav")) return;
    var base = slider.querySelector(".hero-slider-group:not([aria-hidden]) > img.hero-banner");
    var seasonals = slider.querySelectorAll(".hero-slider-group:not([aria-hidden]) .hero-slider-slide[data-seasonal] img");
    if (!base || !seasonals.length) return;

    var banners = [
      { src: base.getAttribute("src"), alt: base.getAttribute("alt") || "" }
    ];
    seasonals.forEach(function (seasonal) {
      banners.push({ src: seasonal.currentSrc || seasonal.getAttribute("src"), alt: seasonal.getAttribute("alt") || "" });
    });
    if (banners.length < 2) return;
    var current = 0;
    var busy = false;
    var paused = false;
    var timer = null;
    var remaining = HOLD_MS;
    var startedAt = 0;
    var overlay = null;

    function preload(src) {
      var im = new Image();
      im.src = src;
      return im.decode ? im.decode().catch(function () {}) : Promise.resolve();
    }
    Promise.all(banners.map(function (b) { return preload(b.src); }));

    function schedule(ms) {
      remaining = ms;
      if (paused) return;
      clearTimeout(timer);
      startedAt = Date.now();
      timer = setTimeout(transition, ms);
    }

    function buildTiles(nextSrc) {
      var W = slider.clientWidth, H = slider.clientHeight;
      overlay = document.createElement("div");
      overlay.className = "hero-mosaic";
      overlay.setAttribute("aria-hidden", "true");
      var tiles = [];
      for (var r = 0; r < ROWS; r++) {
        var y0 = Math.round(r * H / ROWS), y1 = Math.round((r + 1) * H / ROWS);
        for (var c = 0; c < COLS; c++) {
          var x0 = Math.round(c * W / COLS), x1 = Math.round((c + 1) * W / COLS);
          var t = document.createElement("div");
          t.className = "hero-mosaic-tile";
          // 1px overlap on the right/bottom edges avoids hairline gaps between tiles
          var w = x1 - x0 + (c < COLS - 1 ? 1 : 0);
          var h = y1 - y0 + (r < ROWS - 1 ? 1 : 0);
          t.style.left = x0 + "px";
          t.style.top = y0 + "px";
          t.style.width = w + "px";
          t.style.height = h + "px";
          t.style.backgroundImage = 'url("' + nextSrc + '")';
          t.style.backgroundSize = W + "px " + H + "px";
          t.style.backgroundPosition = (-x0) + "px " + (-y0) + "px";
          t.style.transitionDelay = Math.round(Math.random() * STAGGER_MS) + "ms";
          overlay.appendChild(t);
          tiles.push(t);
        }
      }
      slider.appendChild(overlay);
      return tiles;
    }

    function transition(step, manual) {
      if (busy) return;
      busy = true;
      var dir = step === -1 ? -1 : 1;
      var next = (current + dir + banners.length) % banners.length;
      clearTimeout(timer);
      if (reduceMotion.matches) {
        base.setAttribute("src", banners[next].src);
        base.setAttribute("alt", banners[next].alt);
        current = next;
        busy = false;
        schedule(HOLD_MS);
        return;
      }
      preload(banners[next].src).then(function () {
        var tiles = buildTiles(banners[next].src);
        // two frames so the initial (hidden) state is painted before the tiles start fading in
        requestAnimationFrame(function () {
          requestAnimationFrame(function () {
            tiles.forEach(function (t) { t.classList.add("is-in"); });
            if (paused && !manual) pauseTiles();
          });
        });
        setTimeout(finish, STAGGER_MS + TILE_FADE_MS + 120);

        function finish() {
          if (paused && !manual) { setTimeout(finish, 150); return; }
          var img = new Image();
          img.src = banners[next].src;
          var done = function () {
            base.setAttribute("src", banners[next].src);
            base.setAttribute("alt", banners[next].alt);
            // let the swapped base image paint before removing the tiles
            requestAnimationFrame(function () {
              requestAnimationFrame(function () {
                if (overlay && overlay.parentNode) overlay.parentNode.removeChild(overlay);
                overlay = null;
                current = next;
                busy = false;
                schedule(HOLD_MS);
              });
            });
          };
          if (img.decode) img.decode().then(done, done); else done();
        }
      });
    }

    function pauseTiles() {
      if (!overlay) return;
      overlay.querySelectorAll(".hero-mosaic-tile").forEach(function (t) {
        t.getAnimations && t.getAnimations().forEach(function (a) { a.pause(); });
      });
    }
    function resumeTiles() {
      if (!overlay) return;
      overlay.querySelectorAll(".hero-mosaic-tile").forEach(function (t) {
        t.getAnimations && t.getAnimations().forEach(function (a) { a.play(); });
      });
    }
    function pause() {
      if (paused) return;
      paused = true;
      if (!busy) {
        clearTimeout(timer);
        remaining = Math.max(0, remaining - (Date.now() - startedAt));
      }
      pauseTiles();
    }
    function resume() {
      if (!paused) return;
      paused = false;
      resumeTiles();
      if (!busy) schedule(remaining);
    }

    if (window.matchMedia("(hover: hover)").matches) {
      slider.addEventListener("mouseenter", pause);
      slider.addEventListener("mouseleave", resume);
    }
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) pause(); else if (!slider.matches(":hover")) resume();
    });
    // If the window is resized mid-transition, finish on the target banner cleanly.
    window.addEventListener("resize", function () {
      if (overlay && overlay.parentNode) {
        overlay.parentNode.removeChild(overlay);
        overlay = null;
      }
    });


    function addButton(dir, label, path) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "hero-nav " + (dir < 0 ? "hero-nav-prev" : "hero-nav-next");
      btn.setAttribute("aria-label", label);
      btn.innerHTML = '<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true" focusable="false"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="' + path + '"/></svg>';
      btn.addEventListener("click", function (e) {
        e.preventDefault();
        transition(dir, true);
      });
      slider.appendChild(btn);
    }
    addButton(-1, "Previous banner", "M11.5 3.5 L6 9 L11.5 14.5");
    addButton(1, "Next banner", "M6.5 3.5 L12 9 L6.5 14.5");
    slider.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") { e.preventDefault(); transition(-1, true); }
      if (e.key === "ArrowRight") { e.preventDefault(); transition(1, true); }
    });

    schedule(HOLD_MS);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
