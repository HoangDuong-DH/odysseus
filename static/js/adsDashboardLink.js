// adsDashboardLink.js — adds an "Ads Dashboard" entry to the sidebar that opens
// /ads-dashboard in a new tab. Self-contained and non-invasive: it injects one
// list-item next to the existing Search entry and wires a click handler. Safe to
// remove by deleting this file + its <script> tag in index.html.
(function () {
  function make() {
    if (document.getElementById('sidebar-ads-dash-btn')) return true;
    var anchor = document.getElementById('sidebar-search-btn')
      || document.getElementById('sidebar-new-chat-btn');
    if (!anchor || !anchor.parentNode) return false;

    var el = document.createElement('div');
    el.className = 'list-item';
    el.id = 'sidebar-ads-dash-btn';
    el.title = 'Ads command center';
    el.style.cursor = 'pointer';
    el.innerHTML =
      '<svg class="sidebar-action-icon" width="14" height="14" viewBox="0 0 24 24" '
      + 'fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" '
      + 'stroke-linejoin="round" style="position:relative;left:-1px;">'
      + '<line x1="12" y1="20" x2="12" y2="10"/>'
      + '<line x1="18" y1="20" x2="18" y2="4"/>'
      + '<line x1="6" y1="20" x2="6" y2="16"/></svg>'
      + '<span class="grow" style="position:relative;left:-1px;">Ads Dashboard</span>';
    el.addEventListener('click', function () {
      // Native panel (modal) is the primary UI; fall back to the standalone
      // page only if ads.js hasn't loaded for some reason.
      if (typeof window.openAdsPanel === 'function') window.openAdsPanel();
      else window.open('/ads-dashboard', '_blank', 'noopener');
    });
    anchor.parentNode.insertBefore(el, anchor.nextSibling);
    return true;
  }

  function init() {
    if (make()) return;
    // The sidebar can render slightly late — retry briefly, then give up.
    var n = 0;
    var iv = setInterval(function () {
      if (make() || ++n > 20) clearInterval(iv);
    }, 300);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
