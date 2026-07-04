# HANDOFF — Odysseus + CRM + Content/Video (bàn giao session)

> Đọc file này là tiếp tục được dự án y như đang làm. Dành cho Claude/dev mới.

## ⚠️ BẢO MẬT — ĐỌC TRƯỚC
File này chứa **mật khẩu admin**. **GIỮ REPO NÀY PRIVATE.**
Nếu repo là public → **đổi mật khẩu Odysseus ngay** và xoá mục Credentials khỏi git history.

---

## 0. TL;DR — bạn đang tiếp nhận gì
User là **agency nội bộ** làm **social-commerce đa brand** ở VN (TikTok/Shopee/FB/Zalo).
Đã build trên nền **Odysseus** (AI agent platform self-host): tích hợp **SkillSpector** (quét bảo mật skill) + **Meta Ads** (MCP + skill báo cáo + dashboard native) + **CRM playbook** (thiết kế xong) + **video AI bán hàng Shopee** (kịch bản xong).
**Việc tiếp:** build CRM Phase 0 (tầng dữ liệu) và làm video Shopee Mode A.

## 1. Bối cảnh & sở thích người dùng (QUAN TRỌNG — theo đúng)
- Brands: **Viegreen** (trà thảo mộc), **A.V.A**, **Chuyện Thằng Say**. Sản phẩm mẫu video: xịt đuổi gián kiến TINHDAUSACHANH (sả chanh).
- **Sở thích làm việc:**
  - Tích hợp **NATIVE** (panel trong app), **KHÔNG** bolt-on/hyperlink sang trang riêng.
  - **Tiếng Việt đời thường** trong sơ đồ/giải thích (giấu thuật ngữ bên dưới).
  - **Cost-optimal** ($0 nơi có thể), **human-in-loop** (không full-auto).
  - Khi có việc: **cảnh báo trở ngại → giải quyết → rồi mới ra phương án**.
  - Giải thích **cơ chế/logic trước, kỹ thuật sau**.

## 2. Môi trường & vị trí (QUAN TRỌNG)
- Máy **Windows + WSL Ubuntu-24.04**. Mọi lệnh chạy qua `wsl.exe -e bash -lc '...'`.
- **Odysseus LIVE ở WSL:** `/home/hoangdn/ai-tools/odysseus` (KHÔNG dùng bản Windows `D:\ai-tools\odysseus`).
- Chạy server: `http://127.0.0.1:7000`.
- **GPU: Quadro K620 2GB** → quá yếu, **không self-host** model AI video/nặng.
- `ffmpeg`: **chưa cài** (cần cài khi ghép video).
- Git: `origin = https://github.com/HoangDuong-DH/odysseus` (branch **dev**). Auth qua **Windows Git Credential Manager** (đã đăng nhập sẵn) — push chạy tự động.

## 3. CREDENTIALS / KEYS (user cho phép để đầy đủ)
| Cái gì | Giá trị |
|---|---|
| **Odysseus admin** | user: `admin` · pass: `Hoangdn220` (tại http://127.0.0.1:7000) |
| Mật khẩu lưu ở | `data/auth.json` (bcrypt hash) — reset bằng cách ghi hash mới |
| **Meta Ads token** | Token Graph Explorer cũ **ĐÃ HẾT HẠN** → lấy mới (xem dưới) |
| LLM | **local** (`LLM_HOST=localhost`) — Ollama/local, không cần key |
| Pipeboard / Meta app | **chưa cấu hình** (Meta Ads MCP đang dormant) |
| GitHub | Repo `HoangDuong-DH/odysseus`, auth GCM Windows |

**Lấy Meta token mới:** developers.facebook.com/tools/explorer → chọn app → thêm permission `ads_read` → Generate → dán vào `.env`: `META_ACCESS_TOKEN=EAA...` → restart. (Production: dùng **System User token**, business.facebook.com/settings/system-users.)

## 4. File `.env` cần tạo (gitignored — không có trong repo)
```
AUTH_ENABLED=true
LLM_HOST=localhost
SEARXNG_INSTANCE=http://localhost:8080
META_ACCESS_TOKEN=            # dán token Meta mới vào đây để bật dashboard số thật
# ODYSSEUS_SKILLSPECTOR_AUTOSCAN=0
```

## 5. Chạy lại từ FRESH CLONE (nếu máy mới)
```bash
# trong WSL Ubuntu
git clone https://github.com/HoangDuong-DH/odysseus.git && cd odysseus && git checkout dev
python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
ODYSSEUS_ADMIN_PASSWORD=Hoangdn220 ./venv/bin/python setup.py   # sinh data/, admin
# tạo .env (mục 4)
bash scripts/setup_skillspector.sh   # venv riêng cho SkillSpector
python3 -m venv integrations/meta-ads-mcp/.venv && integrations/meta-ads-mcp/.venv/bin/pip install meta-ads-mcp
# chạy:
nohup ./venv/bin/python -m uvicorn app:app --host 127.0.0.1 --port 7000 > /tmp/ody.log 2>&1 &
```
> `data/` và `.env` **gitignored** → clone mới KHÔNG có sẵn skill/mock/token; chạy setup.py sinh admin mới. Mock CRM/ads mất → seed lại nếu cần.

## 6. ĐÃ BUILD GÌ (state hiện tại)

### 6.1 SkillSpector — quét bảo mật skill (XONG)
- `integrations/skillspector/` (venv riêng, isolated) + `services/security/skillspector_service.py`
- `mcp_servers/skillspector_server.py` (built-in MCP `skillspector`) + `routes/security_routes.py` + agent tool `scan_skill_security` (trong `src/agent_tools/`)

### 6.2 Meta Ads — MCP + report + dashboard NATIVE (XONG, chờ token)
- `integrations/meta-ads-mcp/.venv` (pip `meta-ads-mcp`) đăng ký built-in `meta_ads` **dormant** cho tới khi có token — xem `src/builtin_mcp.py` (`_BUILTIN_EXTERNAL_SERVERS`, require_env `PIPEBOARD_API_TOKEN`/`META_APP_ID`/`META_ACCESS_TOKEN`).
- Skill `meta-ads-report` (ở `data/skills/marketing/` — read-only, ghi `data/reports/meta-ads/<brand>/metrics.json`).
- API + trang: `routes/ads_dashboard_routes.py` → `/api/ads/dashboard` + `/ads-dashboard`.
- **Panel NATIVE** (đây là bản chuẩn, không phải trang rời): `static/js/ads.js` (modal `#ads-modal`) + `static/js/adsDashboardLink.js` (mục sidebar mở panel) + `static/index.html` (modal shell + `<script>` tags). CSS/CSP: JS để ngoài file (CSP `script-src 'self'`, không inline).
- Mock data để test: `data/reports/meta-ads/{viegreen,ava,chuyen-thang-say}/metrics.json`.

### 6.3 CRM — THIẾT KẾ XONG, CHƯA CODE
- **`docs/crm/PLAYBOOK.md`** = tài liệu gốc: cơ chế 5 bước · công thức (CLV eq16.2 · CRV eq17.1 · LIFT · RFM · retention/survival · share-of-wallet · **cross-sell (association rules Support/Confidence/Lift)** · **up-sell value-ladder** · purchase sequence) · ma trận CLV×CRV (Champions/Affluents/Advocates/Misers) · campaign 13 bước · loyalty 7-point · journeys (TC-01..12) · guardrails · lộ trình Phase 0–4 · **data model Phase 0** (Contact khóa **SĐT**, Event, Order + **OrderItem bắt buộc cho cross-sell**, Product.tier, Trait, Consent).
- Nguồn khoa học: **Kumar & Reinartz, CRM (Springer 3rd ed.)** — user có PDF.

### 6.4 Video AI bán hàng Shopee — KỊCH BẢN XONG, CHƯA GEN
- Sản phẩm: **xịt đuổi gián kiến TINHDAUSACHANH** (tinh dầu sả chanh, an toàn cho bé, 300/500ml).
- Kịch bản 30s + 6 prompt image→video + voiceover: xem **`docs/video/shopee-tinhdausachanh.md`**.
- Pipeline: Claude sinh kịch bản+prompt → model **image→video CLOUD** (Kling/Luma — KHÔNG self-host vì GPU yếu) → **ffmpeg** ghép (cần cài) + edge-tts giọng Việt (free).
- **Mode A** (bán tự động, làm trước): Claude giao prompt → user gen clip (Kling/Luma free) → Claude ghép ffmpeg. **Mode B** (full-auto): cần API key video → build skill `shopee-video`.
- **Cần user cấp:** ảnh sản phẩm thật (Shopee chặn scrape) + chọn Mode/model.

## 7. VIỆC TIẾP THEO (ưu tiên)
1. **CRM Phase 0** — dựng `services/crm/` theo data model §8 của PLAYBOOK (nhớ **OrderItem** cho cross-sell). Có git/backup trước.
2. **Video Shopee Mode A** — chờ ảnh sản phẩm → chốt prompt cảnh 3–6 → cài ffmpeg → ghép 30s.
3. **Meta Ads** (chờ user) — token mới → dashboard số thật.

## 8. QUYẾT ĐỊNH/KIẾN THỨC quan trọng (đừng làm lại từ đầu)
- **Mẫu tích hợp chuẩn** (đã chứng minh 2 lần): *venv riêng (isolated) + MCP built-in + skill + agent-tool + panel native*. Áp cho mọi tính năng mới.
- Có 2 bản Odysseus: **WSL (live)** vs Windows D: (bỏ qua). Mọi thay đổi làm ở WSL.
- Push GitHub: đã cấu hình GCM → `git push` chạy được không cần nhập lại.
- CRM: dùng **Twenty CRM** (MCP, AGPL free) làm kho + Odysseus làm não; **SĐT** khóa định danh VN; **KOC = Advocates** (đo CRV); guardrail người-duyệt + consent/PDPD.
- Đã nghiên cứu: các repo video (MoneyPrinterTurbo/my-media-kit/short-video-factory) + MCP ads (Meta/Google official + Pipeboard) + CRM (Twenty) + kênh VN (Pancake, Zalo ZNS). Xịt tay bằng deep-research skill.

## 9. Bản đồ file
```
HANDOFF.md                         ← file này
docs/crm/PLAYBOOK.md               ← CRM (cơ chế + công thức + lộ trình)
docs/video/shopee-tinhdausachanh.md← kịch bản video 30s + prompts
static/js/ads.js                   ← panel Ads NATIVE (modal)
static/js/adsDashboardLink.js      ← mục sidebar mở panel
routes/ads_dashboard_routes.py     ← API/trang Ads
src/builtin_mcp.py                 ← đăng ký MCP (skillspector, meta_ads dormant)
services/security/                 ← SkillSpector wrapper
integrations/skillspector/         ← scanner (venv riêng)
integrations/meta-ads-mcp/.venv    ← Meta Ads MCP (pip, gitignored venv)
data/reports/meta-ads/*/metrics.json ← mock (gitignored)
(sắp tạo) services/crm/            ← CRM Phase 0
```
