# Video AI 30s bán hàng Shopee — Xịt đuổi gián kiến TINHDAUSACHANH

**Sản phẩm:** Xịt đuổi gián kiến bếp TINHDAUSACHANH — tinh dầu sả chanh, khử mùi hôi tanh, an toàn cho bé, 300/500ml.
**Định dạng:** dọc 9:16 · 1080×1920 · 30s · 6 cảnh × 5s · giọng nữ Việt (edge-tts) + phụ đề + nhạc nền nhẹ.
**Góc bán:** thảo mộc tự nhiên (sả chanh) · an toàn cho bé · đuổi gián kiến + khử mùi bếp.

## Pipeline
```
Claude sinh kịch bản + prompt → model image→video (Kling/Luma CLOUD) → ffmpeg ghép
Mode A (làm trước): user gen 6 clip từ prompt → Claude ghép. Mode B: API key → tự động.
```
GPU máy yếu (K620 2GB) → KHÔNG self-host. Shopee chặn scrape → user tự gửi ảnh sản phẩm.

## Storyboard (6 cảnh)

### Cảnh 1 (0–5s) · HOOK
- Nguồn: AI gen. Prompt i2v: `Dark kitchen counter at night, a cockroach quickly scurries across, subtle camera push-in, realistic, unsettling mood, 9:16`
- VO: "Bếp nhà bạn vẫn còn gián, kiến bò mỗi đêm?"
- Caption: **GIÁN KIẾN HOÀNH HÀNH?**

### Cảnh 2 (5–10s) · ĐỒNG CẢM
- Nguồn: AI gen. Prompt i2v: `A baby crawling on kitchen floor, mother looking worried in background, soft natural light, gentle camera motion, warm home, 9:16`
- VO: "Xịt hóa chất thì sợ độc hại, ảnh hưởng đến bé và cả nhà."
- Caption: **Hóa chất độc — KHÔNG dám dùng**

### Cảnh 3 (10–15s) · GIẢI PHÁP (hero)
- Nguồn: **ẢNH THẬT chai xịt** (user gửi). Prompt i2v: `Product bottle of natural lemongrass spray on clean kitchen counter, slow elegant light sweep, oil droplets sparkle, keep label sharp and unchanged, premium, 9:16`
- VO: "Đã có Xịt tinh dầu Sả Chanh — đuổi côn trùng từ thảo dược tự nhiên."
- Caption: **TINH DẦU SẢ CHANH 100% tự nhiên**

### Cảnh 4 (15–20s) · CÔNG DỤNG
- Nguồn: **ẢNH THẬT** + icon overlay. Prompt i2v: `The spray bottle with animated benefit icons appearing one by one, clean bright kitchen, subtle zoom, label unchanged, 9:16`
- VO: "Đuổi gián kiến, khử mùi hôi tanh, thơm dịu — an toàn cho bé."
- Caption: ✅ Đuổi gián kiến ✅ Khử mùi ✅ An toàn cho bé

### Cảnh 5 (20–25s) · DEMO
- Nguồn: **ẢNH THẬT** + AI. Prompt i2v: `A hand sprays the bottle toward kitchen corner, fine mist, cockroaches scurry away, kitchen looks fresh and clean, satisfying, 9:16`
- VO: "Xịt một cái — côn trùng biến mất, bếp thơm mát cả ngày."
- Caption: **Xịt phát ăn ngay!**

### Cảnh 6 (25–30s) · CTA
- Nguồn: **ẢNH THẬT** + nút giỏ hàng. Prompt i2v: `Product bottle centered with a glowing 'Add to cart' shopping bag icon pulsing, bright cheerful background, 9:16`
- VO: "Đặt ngay hôm nay — bấm giỏ hàng bên dưới, ưu đãi có hạn!"
- Caption: **BẤM GIỎ HÀNG — Ưu đãi hôm nay!**

## Ghi chú ghép (ffmpeg)
- Cảnh 1–2 = AI gen toàn bộ. Cảnh 3–6 = cần ảnh chai thật (giữ nhãn chính xác cho listing).
- Voiceover: edge-tts giọng Việt (vi-VN-HoaiMy). Phụ đề burn bằng ffmpeg. Nhạc nền volume thấp.
- Xuất: H.264, 1080×1920, ~30s.

## Cần user
1. 2–4 ảnh sản phẩm thật (chai, nhãn, cảnh dùng).
2. Chọn Mode A/B + model (Kling/Luma). Có thể đổi tông (vui/bắt trend vs tin cậy) hoặc nhấn góc bán "an toàn cho bé".
