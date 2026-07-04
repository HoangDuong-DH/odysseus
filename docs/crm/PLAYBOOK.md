# CRM Playbook — Odysseus (multi-brand, thị trường VN)

> Tài liệu định hướng để build CRM vào Odysseus. Nền tảng khoa học: Kumar & Reinartz,
> *Customer Relationship Management: Concept, Strategy, and Tools* (Springer, 3rd ed.).
> Nguyên tắc: **engine TĨNH + nội dung ĐỘNG**, lấy **CLV/CRV làm trục**, **agent đề xuất — người duyệt**.

---

## 0. Nguyên tắc xương sống

- **Engine cố định, mọi thứ trên nó tự tiến hoá** (hồ sơ, phân khúc, luật, tin, model).
- **CLV làm north-star** — phân bổ công sức tỉ lệ giá trị tương lai của khách.
- **CRV (giá trị giới thiệu) đo riêng** — KOC = Advocates, mỏ vàng VN.
- **Agent quét → đề xuất case → NGƯỜI DUYỆT** (mức 2, không full-auto).
- **1 engine × N brand** — mỗi brand tự thích nghi data riêng.
- **VN-first**: SĐT làm khóa định danh · Zalo ZNS · Pancake · COD · PDPD (Nghị định 13/2023).
- **Lõi động trong biên TĨNH**: consent · trần tần suất · brand-safety · người duyệt.

## 1. Cơ chế 5 bước (vòng lặp khép kín)

```
① Cảm nhận    mọi tương tác → 1 sự kiện gắn 1 người
② Hợp nhất+Hiểu  gộp về 1 hồ sơ (SĐT) → suy ra trạng thái
③ Quyết định   trigger (ECA) bật → chọn hành động tốt nhất
④ Hành động    sinh tin 1:1 → gửi đúng kênh
⑤ Học         kết quả → cập nhật hồ sơ → ↺ về ①  (và tự đẻ case mới)
```

## 2. Bộ công thức (mô hình giá trị)

### 2.1 Thu hút & giữ chân
```
Acquisition Rate = số khách có được ÷ số prospect nhắm
Acquisition Cost = tổng chi thu hút ÷ số khách có được
Retention Rate(t) = khách active kỳ t ÷ khách active kỳ t-1
Survival(t)       = Retention(t) × Survival(t-1)
Tuổi thọ kỳ vọng  = 1 ÷ (1 − Retention Rate)
```

### 2.2 RFM (đầu vào để dự đoán CLV)
Chấm mỗi khách 3 trục: **Recency** (mua gần đây) · **Frequency** (tần suất) · **Monetary** (giá trị). Dùng để phân khúc nhanh.

### 2.3 CLV — Customer Lifetime Value (kim chỉ nam) — *eq 16.2*
```
LT_i = Σ_{t=1..n} (GC_t − C_t) ÷ (1 + d)^t
   GC_t = lợi nhuận gộp kỳ t (sách: ~30% biên doanh thu)
   C_t  = chi phí marketing kỳ t
   d    = chiết khấu (vd 1,25%/tháng = 15%/năm)
```
Dạng rút gọn (giữ-chân): `CLV = m × r ÷ (1 + d − r)` với m=biên/năm, r=retention.

### 2.4 CRV — Customer Referral Value — *eq 17.1*
```
CRV_i = Σ (A − a − M + ACQ1)/(1+r)^t   [khách Type-1: sẽ KHÔNG mua nếu không giới thiệu]
      + Σ (ACQ2 − a)/(1+r)^t            [khách Type-2: vẫn mua dù không → chỉ tiết kiệm acquisition]
```
Lưu ý: top-CLV ≠ top-CRV (không trùng nhau) → **phải đo CẢ HAI**.

### 2.5 LIFT — đo độ hiệu quả nhắm mục tiêu — *eq trích nguyên văn*
```
Lift% = (Tỉ lệ phản hồi của decile ÷ Tỉ lệ phản hồi TB) × 100
```
Lift = 3 → nhắm đúng tốt gấp 3 lần gửi đại trà. Dùng để **chấm điểm cơ hội/case**.

### 2.6 Share of Wallet — dư địa để bán thêm
```
Share of Wallet = chi với hãng bạn ÷ tổng chi danh mục của khách
```
SOW thấp = còn nhiều dư địa → ưu tiên cross-sell/kéo-về.

### 2.7 ★ CROSS-SELL — Association Rules (Market Basket)  [MỚI]
Luật *"mua X → mua Y"*:
```
Support     = đơn có CẢ X,Y ÷ tổng đơn
Confidence  = đơn có X,Y ÷ đơn có X
LIFT        = Confidence ÷ (tỉ lệ mua Y nói chung)
```
**Chỉ cross-sell khi LIFT > 1** (lý tưởng > 1,5). Xếp hạng các cặp theo Lift → ra "luật cross-sell".
Với mỗi khách: tìm sản phẩm **chưa mua** có Lift cao với cái **đã mua** → đề xuất.

### 2.8 ★ UP-SELL — thang giá trị (value ladder)  [MỚI]
Không dùng association mà dùng luật kinh tế:
```
Nên up-sell khi:  (giá gói cao − giá hiện tại) × xác suất nâng cấp  >  chi phí mời
```
Trigger: khách mua tier thấp + mua đều → mời tier cao (combo/gói lớn/subscription) + incentive nhỏ.
Đo bằng **uplift AOV** (giá trị đơn TB tăng).

### 2.9 ★ Purchase Sequence (nâng cao)  [MỚI]
Khách mua theo trình tự điển hình (A→B→C) → **đón đầu sản phẩm tiếp theo** đúng lúc thay vì đoán.

## 3. Ma trận CLV × CRV (4 segment)

```
            CRV thấp        CRV cao
CLV cao   AFFLUENTS       CHAMPIONS
          (mua nhiều,     (mua + giới
          ít giới thiệu)   thiệu nhiều)
CLV thấp  MISERS          ADVOCATES = KOC
          (ít cả hai)     (mua ít, giới thiệu nhiều)
```
| Ô | Chiến lược |
|---|---|
| Champions | Chăm VIP, giữ cả 2 |
| Affluents | Đẩy **referral incentive** → kéo lên Champions |
| Advocates (KOC) | Đẩy **mua thêm** (cross/up-sell), giữ referral |
| Misers | Bundle offer, migrate lên |

## 4. Quy trình vận hành

### Campaign Management — 13 bước (4 pha)
LẬP & PHÁT TRIỂN: 1 mục tiêu → 2 phân khúc → 3 truyền thông → 4 **offer (cross/up-sell)** → 5 ngân sách → 6 **test A/B**
THỰC THI: 7 triển khai → 8 giám sát → 9 lường rủi ro
PHÂN TÍCH: 10 đo kết quả → 11 response analysis (LIFT) → 12 profile analysis
PHẢN HỒI: 13 feedback ↺

### Loyalty Program — 7-point checklist
1 mục tiêu rõ · 2 khớp khách/thị trường · 3 quản chi phí · 4 đo lợi ích · 5 **đừng rút LP đang chạy** · 6 thiết kế hiệu quả (học preference) · 7 đủ năng lực vận hành.

## 5. Hành trình khách (test cases tiêu biểu)
- **TC-01** Người lạ → khách ruột (Mới → Quen → VIP)
- **TC-04** KOC nở rộ (đo CRV, nuôi referral)
- **TC-05** Win-back VIP (leo thang A1→A2→A3)
- **TC-06** Khiếu nại → phục hồi (CHẶN promo, route người)
- Cross-sell/Up-sell: bắn ở **"cửa sổ vàng"** (sau mua 3–7 ngày)
- Đặc biệt: gift buyer · seasonal · khách quay lại · Advocate-không-hài-lòng (cờ đỏ)

## 6. Guardrails (biên TĨNH)
| Rủi ro | Lưới an toàn |
|---|---|
| Data bẩn → tin sai người | làm sạch + ngưỡng độ tin |
| Spam | trần tần suất/người + arbitration case |
| Sai lúc nhạy cảm | suppression: khiếu nại/rating thấp → chặn promo |
| Cross-sell lung tung | chỉ Lift > 1 + đúng cửa sổ vàng + 1 đề xuất/lần |
| Cannibalization | đừng up-sell cái khách đằng nào cũng mua |
| Lộ data brand A → B | cô lập multi-tenant tuyệt đối |

## 7. Lộ trình build (4 phase)
| Phase | Làm gì |
|---|---|
| **0 · Nền dữ liệu** ⭐ | data model 360° + ingest 1 nguồn (xem §8) |
| **1 · Hiểu** | tính RFM/CLV/CRV/**Lift cross-sell**/SOW + ma trận 4 ô (job theo lịch) |
| **2 · Hành động** | ECA trigger + 2–3 case (replenishment, win-back, **cross-sell**) + 1 kênh + người duyệt |
| **3 · Tự đẻ case + UI** | agent đề xuất + panel Command Center native |
| **4 · Mở rộng** | đa kênh + A/B + full multi-brand |

## 8. Phase 0 — Data model (chi tiết)
Khóa định danh = **SĐT**. Các thực thể:

```
Contact   : sđt(PK) · tên · kênh nguồn · consent · created_at
Identity  : contact_id · loại(zalo/fb/shopee/tiktok) · external_id   (để stitch)
Event     : contact_id · loại · payload · ts          (mọi tương tác)
Order     : id · contact_id · ts · tổng · kênh
OrderItem : order_id · product_id · qty · price        ← BẮT BUỘC cho Market Basket/cross-sell
Product   : id · tên · tier · giá · danh mục           ← tier để up-sell
Trait     : contact_id · rfm · clv · crv · stage · segment(4 ô) · share_of_wallet
            · next_best_offer · cross_sell_recos        ← kết quả tính ở Phase 1
Consent   : contact_id · kênh · opt_in · ts            (PDPD)
```

> **Vì sao OrderItem bắt buộc:** không lưu *từng sản phẩm trong đơn* thì KHÔNG tính được
> Support/Confidence/Lift → KHÔNG làm được cross-sell. Đây là điểm dễ bỏ sót nhất ở Phase 0.

**Cross-sell/up-sell chảy qua các phase thế nào:**
- Phase 0: lưu `OrderItem` + `Product.tier`.
- Phase 1: tính bảng **Lift** các cặp sản phẩm → ghi `Trait.cross_sell_recos`; tính `share_of_wallet`.
- Phase 2: case "cross-sell" bắn `next_best_offer` ở cửa sổ vàng; case "up-sell" theo value ladder.

---
*Cập nhật: gộp công thức cross-sell/up-sell (§2.7–2.9) + yêu cầu OrderItem vào Phase 0.*
