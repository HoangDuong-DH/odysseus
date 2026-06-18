# routes/ads_dashboard_routes.py
"""Ads monitoring dashboard — a persistent page + JSON API for tracking Meta Ads
KPIs across brands.

Data source: the `meta-ads-report` skill writes one
`data/reports/meta-ads/<brand>/metrics.json` per brand (latest snapshot + 7-day
trend + alerts). This route reads those files and renders a self-contained
dashboard. No external CDN (CSP-safe): charts are inline SVG, and the page logic
loads from /static/js/ads-dashboard-page.js (script-src 'self') — never an inline
<script> or inline event handler, both of which Odysseus's CSP blocks.

Empty state is honest — until a real campaign runs and the skill writes a
metrics.json, the page shows "no data yet" and offers a client-side demo
preview so the layout can be evaluated.
"""

import json
import os
from datetime import datetime, timezone

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse

from src.constants import DATA_DIR

REPORTS_ROOT = os.path.join(DATA_DIR, "reports", "meta-ads")


def _load_brands() -> list:
    out = []
    if not os.path.isdir(REPORTS_ROOT):
        return out
    for name in sorted(os.listdir(REPORTS_ROOT)):
        mfile = os.path.join(REPORTS_ROOT, name, "metrics.json")
        if os.path.isfile(mfile):
            try:
                with open(mfile, encoding="utf-8") as f:
                    d = json.load(f)
                if isinstance(d, dict):
                    d.setdefault("brand", name)
                    out.append(d)
            except Exception:
                continue
    return out


def setup_ads_dashboard_routes() -> APIRouter:
    router = APIRouter(tags=["ads-dashboard"])

    @router.get("/api/ads/dashboard")
    async def ads_data(request: Request):
        return JSONResponse({
            "brands": _load_brands(),
            "generated_at": datetime.now(timezone.utc).isoformat(),
        })

    @router.get("/ads-dashboard", response_class=HTMLResponse)
    async def ads_page(request: Request):
        return HTMLResponse(_PAGE_HTML)

    return router


_PAGE_HTML = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ads command center · Odysseus</title>
<style>
  :root{
    --bg:#faf9f5; --surface:#ffffff; --surface2:#f1efe8; --text:#2c2c2a; --muted:#5f5e5a;
    --border:rgba(0,0,0,.12); --info:#185fa5; --info-bg:#e6f1fb; --success:#0f6e56; --success-bg:#e1f5ee;
    --warn:#854f0b; --warn-bg:#faeeda; --danger:#a32d2d; --danger-bg:#fcebeb; --blue:#378add; --teal:#1d9e75;
  }
  @media (prefers-color-scheme:dark){
    :root{ --bg:#1f1e1c; --surface:#2a2927; --surface2:#34322f; --text:#ece9e3; --muted:#a8a59d;
      --border:rgba(255,255,255,.14); --info:#85b7eb; --info-bg:#0c447c; --success:#5dcaa5; --success-bg:#085041;
      --warn:#fac775; --warn-bg:#633806; --danger:#f09595; --danger-bg:#791f1f; }
  }
  *{box-sizing:border-box}
  body{margin:0; background:var(--bg); color:var(--text); font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; line-height:1.55;}
  .wrap{max-width:920px; margin:0 auto; padding:24px 20px 48px;}
  .row{display:flex; align-items:center; gap:12px; flex-wrap:wrap;}
  .between{justify-content:space-between}
  h1{font-size:20px; font-weight:500; margin:0;}
  .status{display:flex; gap:16px; flex-wrap:wrap; font-size:13px; background:var(--surface2); border-radius:8px; padding:10px 14px; margin:14px 0 20px;}
  .status span{display:flex; align-items:center; gap:5px;}
  .tabs{display:flex; gap:6px; flex-wrap:wrap;}
  .tab{font-size:13px; padding:5px 12px; border-radius:8px; border:.5px solid var(--border); background:transparent; color:var(--muted); cursor:pointer;}
  .tab.on{border-color:var(--info); background:var(--info-bg); color:var(--info);}
  .kpis{display:grid; grid-template-columns:repeat(auto-fit,minmax(120px,1fr)); gap:12px; margin:18px 0 24px;}
  .kpi{background:var(--surface2); border-radius:8px; padding:12px 14px;}
  .kpi .l{font-size:13px; color:var(--muted); margin-bottom:6px;}
  .kpi .v{font-size:22px; font-weight:500;}
  .kpi .d{font-size:12px; margin-top:2px;}
  .up{color:var(--success)} .down{color:var(--danger)} .neu{color:var(--muted)}
  .sec{font-size:14px; color:var(--muted); margin:0 0 8px;}
  .card{background:var(--surface); border:.5px solid var(--border); border-radius:12px; padding:16px;}
  .alert{display:flex; gap:10px; align-items:flex-start; background:var(--surface); border:.5px solid var(--border); border-radius:8px; padding:10px 12px; margin-bottom:8px;}
  .dot{width:10px; height:10px; border-radius:50%; margin-top:5px; flex:none;}
  .alert .t{font-size:14px; font-weight:500;}
  .alert .s{font-size:13px; color:var(--muted);}
  button.act{font-size:13px; padding:7px 14px; border-radius:8px; border:.5px solid var(--border); background:var(--surface); color:var(--text); cursor:pointer;}
  button.act:hover{background:var(--surface2)}
  .empty{text-align:center; padding:40px 20px; color:var(--muted);}
  svg text{fill:var(--muted); font-size:11px;}
  .legend{display:flex; gap:16px; font-size:12px; color:var(--muted); margin-bottom:6px;}
  .legend i{width:10px;height:10px;border-radius:2px;display:inline-block;vertical-align:-1px;margin-right:4px;}
</style>
</head>
<body>
<div class="wrap">
  <div class="row between">
    <h1>Ads command center</h1>
    <div class="tabs" id="tabs"></div>
  </div>
  <div class="status" id="status">Đang tải…</div>
  <div id="body"></div>
  <div class="row" style="margin-top:22px;">
    <button class="act" id="refreshBtn">↻ Làm mới</button>
    <button class="act" id="demoBtn">Xem demo</button>
  </div>
  <p style="font-size:12px;color:var(--muted);margin-top:18px;">
    Dữ liệu do skill <code>meta-ads-report</code> ghi vào <code>data/reports/meta-ads/&lt;brand&gt;/metrics.json</code>.
    Chạy báo cáo trong chat Odysseus để cập nhật.
  </p>
</div>
<script src="/static/js/ads-dashboard-page.js"></script>
</body>
</html>
"""
