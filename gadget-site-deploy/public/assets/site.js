// Small "All courses" button shown on every page of the site.
(function () {
  if (location.pathname === "/" || document.getElementById("site-home-btn")) return;
  var a = document.createElement("a");
  a.id = "site-home-btn";
  a.href = "/";
  a.textContent = "← All courses";
  a.setAttribute("aria-label", "Back to all courses");
  a.style.cssText = [
    "position:fixed", "left:14px", "bottom:14px", "z-index:2147483000",
    "padding:7px 13px", "border-radius:999px", "font:600 13px system-ui,sans-serif",
    "text-decoration:none", "background:rgba(29,29,31,.88)", "color:#fff",
    "box-shadow:0 2px 10px rgba(0,0,0,.18)", "backdrop-filter:blur(4px)"
  ].join(";");
  var css = document.createElement("style");
  css.textContent = "@media print{#site-home-btn{display:none!important}}";
  document.head.appendChild(css);
  document.body.appendChild(a);
})();
