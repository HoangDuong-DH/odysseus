// ads-dashboard-page.js — logic for the /ads-dashboard page.
// Served from /static (CSP script-src 'self') so it isn't blocked like an inline
// script would be. No inline event handlers anywhere — everything via
// addEventListener / element.onclick assignment.
(function () {
  var DEMO = { brands: [
    { brand: "viegreen", label: "Viegreen", account_id: "act_demo", currency: "VND", updated_at: "2026-06-17",
      kpis: { spend: 12400000, reach: 318000, ctr: 2.1, cpa: 38000, roas: 3.2 },
      deltas: { spend: 8, reach: 5, ctr: -12, cpa: 5, roas: -18 },
      trend: [{ d: "T2", spend: 1.6, roas: 3.6 }, { d: "T3", spend: 1.8, roas: 3.5 }, { d: "T4", spend: 1.7, roas: 3.4 }, { d: "T5", spend: 2.0, roas: 3.0 }, { d: "T6", spend: 1.9, roas: 2.9 }, { d: "T7", spend: 1.6, roas: 3.1 }, { d: "CN", spend: 1.8, roas: 3.2 }],
      alerts: [{ severity: "red", title: "Campaign 'Trà thanh nhiệt' — CPA tăng 42%", detail: "Đốt tiền 2 ngày, 0 đơn" }, { severity: "amber", title: "ROAS giảm 18% so tuần trước", detail: "Cần xem lại creative/audience" }] },
    { brand: "chuyen-thang-say", label: "Chuyện Thằng Say", account_id: "act_demo2", currency: "VND", updated_at: "2026-06-17",
      kpis: { spend: 8900000, reach: 540000, ctr: 3.4, cpa: 22000, roas: 4.1 },
      deltas: { spend: 14, reach: 21, ctr: 7, cpa: -11, roas: 15 },
      trend: [{ d: "T2", spend: 1.0, roas: 3.6 }, { d: "T3", spend: 1.2, roas: 3.7 }, { d: "T4", spend: 1.3, roas: 3.9 }, { d: "T5", spend: 1.4, roas: 4.0 }, { d: "T6", spend: 1.3, roas: 4.0 }, { d: "T7", spend: 1.3, roas: 4.1 }, { d: "CN", spend: 1.4, roas: 4.1 }],
      alerts: [{ severity: "green", title: "Campaign hiệu quả nhất tuần", detail: "ROAS 4,1x — cân nhắc tăng ngân sách (cần duyệt)" }] }
  ] };

  var state = { brands: [], active: 0, demo: false };
  var vnd = function (v) { return Math.round(v).toLocaleString('vi-VN') + ' ₫'; };
  var tr = function (v) { return (v / 1e6).toFixed(1).replace('.', ',') + ' tr ₫'; };
  var pct = function (v) { return (v).toFixed(1).replace('.', ',') + '%'; };

  function deltaCls(metric, d) {
    if (d === 0 || d == null) return 'neu';
    var good = (metric === 'cpa') ? d < 0 : (metric === 'spend' ? null : d > 0);
    if (good === null) return 'neu';
    return good ? 'up' : 'down';
  }
  function arrow(d) { return (d >= 0 ? '▲' : '▼') + ' ' + Math.abs(d) + '%'; }
  function sevColor(s) { return s === 'red' ? 'var(--danger)' : s === 'amber' ? 'var(--warn)' : s === 'green' ? 'var(--success)' : 'var(--muted)'; }

  function sparkline(trend) {
    if (!trend || !trend.length) return '';
    var w = 880, h = 200, p = 28;
    var sp = trend.map(function (x) { return x.spend; }), ro = trend.map(function (x) { return x.roas; });
    var maxS = Math.max.apply(null, sp) || 1, maxR = Math.max.apply(null, ro) || 1;
    var n = trend.length, dx = (w - 2 * p) / (n - 1 || 1);
    function pts(arr, max) { return arr.map(function (v, i) { return (p + i * dx).toFixed(1) + ',' + (h - p - (v / max) * (h - 2 * p)).toFixed(1); }).join(' '); }
    var labels = trend.map(function (x, i) { return '<text x="' + (p + i * dx).toFixed(1) + '" y="' + (h - 8) + '" text-anchor="middle">' + x.d + '</text>'; }).join('');
    return '<div class="legend"><span><i style="background:var(--blue)"></i>Chi tiêu</span><span><i style="background:var(--teal)"></i>ROAS</span></div>'
      + '<svg viewBox="0 0 ' + w + ' ' + h + '" width="100%" role="img" aria-label="Xu hướng chi tiêu và ROAS 7 ngày">'
      + '<polyline fill="none" stroke="var(--blue)" stroke-width="2" points="' + pts(sp, maxS) + '"/>'
      + '<polyline fill="none" stroke="var(--teal)" stroke-width="2" stroke-dasharray="5 4" points="' + pts(ro, maxR) + '"/>'
      + labels + '</svg>';
  }

  function render() {
    var bs = state.demo ? DEMO.brands : state.brands;
    var demoBtn = document.getElementById('demoBtn');
    if (demoBtn) demoBtn.textContent = state.demo ? 'Tắt demo' : 'Xem demo';
    var st = document.getElementById('status');
    if (state.demo) {
      st.innerHTML = '<span style="color:var(--warn)">● Chế độ DEMO — số liệu minh hoạ</span>';
    } else {
      st.innerHTML = '<span style="color:var(--success)">● Meta Ads kết nối · 37 tools</span>'
        + '<span style="color:var(--muted)">act_727562538181670</span>'
        + '<span style="color:var(--warn)">Account thật: 0 chi tiêu</span>';
    }
    var tabs = document.getElementById('tabs'), body = document.getElementById('body');
    if (!bs.length) {
      tabs.innerHTML = '';
      body.innerHTML = '<div class="empty"><div style="font-size:34px;opacity:.5">○</div><p>Chưa có dữ liệu báo cáo.</p>'
        + '<p style="font-size:13px">Chạy <code>meta-ads-report</code> cho một brand có campaign đang chạy, '
        + 'hoặc bấm <b>Xem demo</b> để xem trước giao diện.</p></div>';
      return;
    }
    if (state.active >= bs.length) state.active = 0;
    tabs.innerHTML = bs.map(function (b, i) { return '<button class="tab' + (i === state.active ? ' on' : '') + '" data-i="' + i + '">' + (b.label || b.brand) + '</button>'; }).join('');
    Array.prototype.forEach.call(tabs.querySelectorAll('.tab'), function (t) { t.onclick = function () { state.active = +t.getAttribute('data-i'); render(); }; });
    var b = bs[state.active], k = b.kpis || {}, d = b.deltas || {};
    function card(metric, label, val) {
      var dl = d[metric]; var cls = deltaCls(metric, dl);
      return '<div class="kpi"><div class="l">' + label + '</div><div class="v">' + val + '</div>' + (dl != null ? '<div class="d ' + cls + '">' + arrow(dl) + '</div>' : '') + '</div>';
    }
    var alerts = (b.alerts || []).map(function (a) {
      return '<div class="alert"><span class="dot" style="background:' + sevColor(a.severity) + '"></span>'
        + '<div><div class="t">' + a.title + '</div><div class="s">' + (a.detail || '') + '</div></div></div>';
    }).join('') || '<div class="s" style="color:var(--muted);font-size:13px">Không có cảnh báo.</div>';
    body.innerHTML =
      '<div class="kpis">'
      + card('spend', 'Chi tiêu', k.spend != null ? tr(k.spend) : '—')
      + card('reach', 'Tiếp cận', k.reach != null ? (k.reach >= 1000 ? (k.reach / 1000).toFixed(0) + 'K' : k.reach) : '—')
      + card('ctr', 'CTR', k.ctr != null ? pct(k.ctr) : '—')
      + card('cpa', 'CPA', k.cpa != null ? vnd(k.cpa) : '—')
      + card('roas', 'ROAS', k.roas != null ? (k.roas).toFixed(1).replace('.', ',') + 'x' : '—')
      + '</div>'
      + '<p class="sec">Chi tiêu & ROAS — 7 ngày</p><div class="card" style="margin-bottom:24px">' + (sparkline(b.trend) || '<div class="s">Chưa có chuỗi thời gian.</div>') + '</div>'
      + '<p class="sec">Cảnh báo bất thường</p>' + alerts;
  }

  function wire() {
    var demoBtn = document.getElementById('demoBtn');
    if (demoBtn) demoBtn.addEventListener('click', function () { state.demo = !state.demo; state.active = 0; render(); });
    var refreshBtn = document.getElementById('refreshBtn');
    if (refreshBtn) refreshBtn.addEventListener('click', function () { location.reload(); });
    fetch('/api/ads/dashboard', { credentials: 'same-origin' })
      .then(function (r) { return r.json(); })
      .then(function (j) { state.brands = (j && j.brands) || []; render(); })
      .catch(function () { state.brands = []; render(); });
    render();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire);
  else wire();
})();
