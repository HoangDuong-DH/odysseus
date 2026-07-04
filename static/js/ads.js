// ads.js — native Ads command center panel (modal), matching the Memory/Skills
// pattern: a #ads-modal that toggles the "hidden" class. All rendering injected
// here; no inline <script> or inline event handlers (CSP-safe). Theme-aware:
// background uses var(--bg), text inherits, surfaces use neutral alpha grays.
(function () {
  var C = {
    surf: 'rgba(127,127,127,0.10)', bord: 'rgba(127,127,127,0.26)',
    blue: '#378add', teal: '#1d9e75', green: '#2e9e6f', amber: '#cf8a12',
    red: '#d65a5a', info: '#3b82c4'
  };
  var DEMO = { brands: [
    { brand: 'viegreen', label: 'Viegreen', kpis: { spend: 12400000, reach: 318000, ctr: 2.1, cpa: 38000, roas: 3.2 },
      deltas: { spend: 8, reach: 5, ctr: -12, cpa: 5, roas: -18 },
      trend: [{ d: 'T2', spend: 1.6, roas: 3.6 }, { d: 'T3', spend: 1.8, roas: 3.5 }, { d: 'T4', spend: 1.7, roas: 3.4 }, { d: 'T5', spend: 2.0, roas: 3.0 }, { d: 'T6', spend: 1.9, roas: 2.9 }, { d: 'T7', spend: 1.6, roas: 3.1 }, { d: 'CN', spend: 1.8, roas: 3.2 }],
      alerts: [{ severity: 'red', title: "Campaign 'Trà thanh nhiệt' — CPA tăng 42%", detail: 'Đốt tiền 2 ngày, 0 đơn' }, { severity: 'amber', title: 'ROAS giảm 18% so tuần trước', detail: 'Cần xem lại creative/audience' }] },
    { brand: 'chuyen-thang-say', label: 'Chuyện Thằng Say', kpis: { spend: 8900000, reach: 540000, ctr: 3.4, cpa: 22000, roas: 4.1 },
      deltas: { spend: 14, reach: 21, ctr: 7, cpa: -11, roas: 15 },
      trend: [{ d: 'T2', spend: 1.0, roas: 3.6 }, { d: 'T3', spend: 1.2, roas: 3.7 }, { d: 'T4', spend: 1.3, roas: 3.9 }, { d: 'T5', spend: 1.4, roas: 4.0 }, { d: 'T6', spend: 1.3, roas: 4.0 }, { d: 'T7', spend: 1.3, roas: 4.1 }, { d: 'CN', spend: 1.4, roas: 4.1 }],
      alerts: [{ severity: 'green', title: 'Campaign hiệu quả nhất tuần', detail: 'ROAS 4,1x — cân nhắc tăng ngân sách (cần duyệt)' }] }
  ] };

  var state = { brands: [], active: 0, demo: false, loaded: false };
  var vnd = function (v) { return Math.round(v).toLocaleString('vi-VN') + ' ₫'; };
  var tr = function (v) { return (v / 1e6).toFixed(1).replace('.', ',') + ' tr ₫'; };
  var pct = function (v) { return (v).toFixed(1).replace('.', ',') + '%'; };
  var deltaCls = function (m, d) { if (d === 0 || d == null) return ''; var good = (m === 'cpa') ? d < 0 : (m === 'spend' ? null : d > 0); if (good === null) return ''; return good ? 'up' : 'down'; };
  var deltaColor = function (cls) { return cls === 'up' ? C.green : cls === 'down' ? C.red : 'inherit'; };
  var arrow = function (d) { return (d >= 0 ? '▲' : '▼') + ' ' + Math.abs(d) + '%'; };
  var sevColor = function (s) { return s === 'red' ? C.red : s === 'amber' ? C.amber : s === 'green' ? C.green : 'inherit'; };

  function sparkline(trend) {
    if (!trend || !trend.length) return '';
    var w = 760, h = 190, p = 26;
    var sp = trend.map(function (x) { return x.spend; }), ro = trend.map(function (x) { return x.roas; });
    var maxS = Math.max.apply(null, sp) || 1, maxR = Math.max.apply(null, ro) || 1;
    var n = trend.length, dx = (w - 2 * p) / (n - 1 || 1);
    function pts(a, m) { return a.map(function (v, i) { return (p + i * dx).toFixed(1) + ',' + (h - p - (v / m) * (h - 2 * p)).toFixed(1); }).join(' '); }
    var lab = trend.map(function (x, i) { return '<text x="' + (p + i * dx).toFixed(1) + '" y="' + (h - 6) + '" text-anchor="middle" fill="currentColor" opacity="0.55" font-size="11">' + x.d + '</text>'; }).join('');
    return '<div style="display:flex;gap:16px;font-size:12px;opacity:.7;margin-bottom:6px"><span><span style="display:inline-block;width:10px;height:10px;border-radius:2px;background:' + C.blue + ';vertical-align:-1px;margin-right:4px"></span>Chi tiêu</span><span><span style="display:inline-block;width:10px;height:10px;border-radius:2px;background:' + C.teal + ';vertical-align:-1px;margin-right:4px"></span>ROAS</span></div>'
      + '<svg viewBox="0 0 ' + w + ' ' + h + '" width="100%" role="img" aria-label="Xu hướng chi tiêu và ROAS 7 ngày">'
      + '<polyline fill="none" stroke="' + C.blue + '" stroke-width="2" points="' + pts(sp, maxS) + '"/>'
      + '<polyline fill="none" stroke="' + C.teal + '" stroke-width="2" stroke-dasharray="5 4" points="' + pts(ro, maxR) + '"/>' + lab + '</svg>';
  }

  function render() {
    var host = document.getElementById('ads-modal-body');
    if (!host) return;
    var bs = state.demo ? DEMO.brands : state.brands;
    var statusHtml = state.demo
      ? '<span style="color:' + C.amber + '">● Chế độ DEMO — số liệu minh hoạ</span>'
      : '<span style="color:' + C.green + '">● Meta Ads · 37 tools</span><span style="opacity:.6">act_727562538181670</span><span style="color:' + C.amber + '">Account thật: 0 chi tiêu</span>';

    var tabsHtml = bs.map(function (b, i) {
      var on = i === state.active;
      return '<button class="ads-tab" data-i="' + i + '" style="font-size:13px;padding:5px 12px;border-radius:8px;cursor:pointer;border:.5px solid ' + (on ? C.info : C.bord) + ';background:' + (on ? 'rgba(55,138,221,0.14)' : 'transparent') + ';color:' + (on ? C.info : 'inherit') + ';' + (on ? '' : 'opacity:.75') + '">' + (b.label || b.brand) + '</button>';
    }).join('');

    var bodyHtml;
    if (!bs.length) {
      bodyHtml = '<div style="text-align:center;padding:40px 20px;opacity:.7"><div style="font-size:32px;opacity:.5">○</div>'
        + '<p>Chưa có dữ liệu báo cáo.</p><p style="font-size:13px">Chạy <code>meta-ads-report</code> cho một brand có campaign đang chạy, hoặc bấm <b>Xem demo</b>.</p></div>';
    } else {
      if (state.active >= bs.length) state.active = 0;
      var b = bs[state.active], k = b.kpis || {}, d = b.deltas || {};
      function card(m, l, v) {
        var dl = d[m], cls = deltaCls(m, dl);
        return '<div style="background:' + C.surf + ';border-radius:8px;padding:12px 14px">'
          + '<div style="font-size:13px;opacity:.62;margin-bottom:6px">' + l + '</div>'
          + '<div style="font-size:22px;font-weight:500">' + v + '</div>'
          + (dl != null ? '<div style="font-size:12px;margin-top:2px;color:' + deltaColor(cls) + '">' + arrow(dl) + '</div>' : '') + '</div>';
      }
      var alerts = (b.alerts || []).map(function (a) {
        return '<div style="display:flex;gap:10px;align-items:flex-start;border:.5px solid ' + C.bord + ';border-radius:8px;padding:10px 12px;margin-bottom:8px">'
          + '<span style="width:10px;height:10px;border-radius:50%;margin-top:5px;flex:none;background:' + sevColor(a.severity) + '"></span>'
          + '<div><div style="font-size:14px;font-weight:500">' + a.title + '</div><div style="font-size:13px;opacity:.62">' + (a.detail || '') + '</div></div></div>';
      }).join('') || '<div style="font-size:13px;opacity:.6">Không có cảnh báo.</div>';
      bodyHtml = '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:12px;margin:16px 0 22px">'
        + card('spend', 'Chi tiêu', k.spend != null ? tr(k.spend) : '—')
        + card('reach', 'Tiếp cận', k.reach != null ? (k.reach >= 1000 ? (k.reach / 1000).toFixed(0) + 'K' : k.reach) : '—')
        + card('ctr', 'CTR', k.ctr != null ? pct(k.ctr) : '—')
        + card('cpa', 'CPA', k.cpa != null ? vnd(k.cpa) : '—')
        + card('roas', 'ROAS', k.roas != null ? (k.roas).toFixed(1).replace('.', ',') + 'x' : '—')
        + '</div><p style="font-size:14px;opacity:.7;margin:0 0 8px">Chi tiêu &amp; ROAS — 7 ngày</p>'
        + '<div style="border:.5px solid ' + C.bord + ';border-radius:12px;padding:14px;margin-bottom:22px">' + (sparkline(b.trend) || '<div style="opacity:.6;font-size:13px">Chưa có chuỗi thời gian.</div>') + '</div>'
        + '<p style="font-size:14px;opacity:.7;margin:0 0 8px">Cảnh báo bất thường</p>' + alerts;
    }

    host.innerHTML =
      '<div style="display:flex;gap:16px;flex-wrap:wrap;font-size:13px;background:' + C.surf + ';border-radius:8px;padding:10px 14px;margin-bottom:16px">' + statusHtml + '</div>'
      + '<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:6px">' + tabsHtml + '</div>'
      + bodyHtml
      + '<div style="display:flex;gap:8px;margin-top:22px">'
      + '<button id="ads-refresh" style="font-size:13px;padding:7px 14px;border-radius:8px;cursor:pointer;border:.5px solid ' + C.bord + ';background:transparent;color:inherit">↻ Làm mới</button>'
      + '<button id="ads-demo" style="font-size:13px;padding:7px 14px;border-radius:8px;cursor:pointer;border:.5px solid ' + C.bord + ';background:transparent;color:inherit">' + (state.demo ? 'Tắt demo' : 'Xem demo') + '</button></div>'
      + '<p style="font-size:12px;opacity:.55;margin-top:16px">Dữ liệu do skill <code>meta-ads-report</code> ghi ra. Chạy báo cáo trong chat để cập nhật.</p>';

    Array.prototype.forEach.call(host.querySelectorAll('.ads-tab'), function (t) {
      t.addEventListener('click', function () { state.active = +t.getAttribute('data-i'); render(); });
    });
    var rb = document.getElementById('ads-refresh');
    if (rb) rb.addEventListener('click', function () { state.loaded = false; fetchData(); });
    var db = document.getElementById('ads-demo');
    if (db) db.addEventListener('click', function () { state.demo = !state.demo; state.active = 0; render(); });
  }

  function fetchData() {
    fetch('/api/ads/dashboard', { credentials: 'same-origin' })
      .then(function (r) { return r.json(); })
      .then(function (j) { state.brands = (j && j.brands) || []; state.loaded = true; render(); })
      .catch(function () { state.brands = []; state.loaded = true; render(); });
  }

  function openAdsPanel() {
    var modal = document.getElementById('ads-modal');
    if (!modal) return;
    modal.classList.remove('hidden');
    if (!state.loaded) { render(); fetchData(); } else { render(); }
  }
  function closeAdsPanel() {
    var modal = document.getElementById('ads-modal');
    if (modal) modal.classList.add('hidden');
  }

  function wire() {
    var close = document.getElementById('close-ads-modal');
    if (close) close.addEventListener('click', closeAdsPanel);
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        var modal = document.getElementById('ads-modal');
        if (modal && !modal.classList.contains('hidden')) closeAdsPanel();
      }
    });
    window.openAdsPanel = openAdsPanel;
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire);
  else wire();
})();
