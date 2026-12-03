# Bản vẽ kĩ thuật — Phong cách chibi "hạt đậu"

Tài liệu chuẩn để dựng **bất kì nhân vật mới** theo cùng phong cách với bộ Tây Du Ký trong thư mục này.
Mọi số đo tính theo đơn vị SVG (px) trên khung chuẩn. Mã nguồn tham chiếu: [scripts/gen_characters.py](../scripts/gen_characters.py).

> **Từ 12/2026, mọi nhân vật mới theo 4 quy tắc ở mục 0** (góc 3/4, không cánh tay, không miệng, 6 biểu cảm).
> 8 nhân vật cũ (Tây Du Ký + Edison) vẫn là góc chính diện, đừng lấy khuôn mặt, cánh tay hay miệng của chúng làm mẫu.
> Khung, tỉ lệ, nét, bảng màu (mục 1–9) vẫn giữ nguyên.

---

## 0. Bốn quy tắc cho nhân vật mới

| # | Quy tắc | Cách làm trong `gen_characters.py` |
|---|---|---|
| 1 | **Góc 3/4, mặt hướng phải** | Mặt bằng `face_part()`, tai sau bằng `ear34()`, chân bằng `feet34()`, chi tiết mặt trước của thân đặt trên trục `FRONT = 118` |
| 2 | **Không vẽ cánh tay**, bàn tay chỉ hiện khi thao tác | Chỉ dùng bàn tay tròn `hand()`. Không cầm đồ vật thì khai báo `"hidden": ["tay"]` trong `RIG`, và hình thái nào cần tay thì đặt `"tay": {"a": 100}` |
| 3 | **Mặc định không vẽ miệng** | Biểu cảm `binh-thuong` chỉ có mắt nhắm cười và má hồng. Miệng chỉ xuất hiện ở 5 biểu cảm còn lại |
| 4 | **6 biểu cảm cho mọi nhân vật dáng người** | `face_part()` tự sinh đủ 6 biểu cảm; script xuất thêm `<mã>-bieu-cam.svg`. Thú bốn chân (`"kind": "thu-4-chan"`) được miễn |

### 0.1 Hình học góc 3/4

| Chi tiết | Thông số |
|---|---|
| Đầu | Giữ nguyên: tròn r 37 tại (110, 100) |
| Tâm mặt | Lệch phải `TURN = 8`: mặt ở `(118, 104)` |
| Mắt gần (trái) | `x = fx − 12`, rộng đủ |
| Mắt xa (phải) | `x = fx + 12`, hẹp còn **85%** |
| Má hồng | Gần: rx 6 ry 3.5 tại `fx − 18`; xa: rx 4.5 ry 3.2 tại `fx + 17` |
| Tai | Chỉ một tai ở phía sau (trái) tại `cx − 27…−35`, vẽ sau đầu, trước tóc. Tai phải bị đầu che |
| Tóc | Khối tóc dày ở phía sau (trái), mái hất về phía mặt (phải). Không che tai |
| Thân | Giữ dáng hạt đậu. Cổ áo, nút, thắt lưng, nơ dồn về trục `x = 118` |
| Chân | Chân sau (trái) `(99, 267)` rx 11; chân trước (phải) `(125, 268)` rx 12.5. Pivot dùng `PIVOTS_34` |
| Đạo cụ | Vẫn ở bên phải nhân vật (phía mặt hướng tới) |

### 0.2 Sáu biểu cảm

| Mã | Mắt | Lông mày | Miệng | Thêm |
|---|---|---|---|---|
| `binh-thuong` | Nhắm cười (cung lên) | Không | **Không** | Má hồng |
| `vui` | Nhắm cười cong hơn | Không | Há hình chữ D, tô `#a33a32` | Má hồng đậm |
| `buon` | Chấm r 3.4 | Đầu trong nhướng lên | Cung úp nhỏ | Giọt nước mắt dưới mắt gần, má nhạt |
| `gian` | Chấm r 3.6 | Đầu trong cụp xuống, dày 3.5 | Cung úp | Dấu nổi gân đỏ trên đầu, không má hồng |
| `ngac-nhien` | Chấm to r 4.8 | Cung nhướng cao | Chữ O nhỏ | Má hồng |
| `so` | Chấm nhỏ r 3 | Đầu trong nhướng lên | Lượn sóng | Giọt mồ hôi phía sau đầu, không má hồng |

Mọi biểu cảm có điểm sáng trắng r 1.3 trong mắt mở. Không vẽ mũi, lông mi.

### 0.3 Bàn tay khi thao tác

- Bàn tay là hình tròn lơ lửng r 7–8 (`hand()`), không nối với thân bằng cánh tay hay tay áo.
- Nhân vật **cầm đồ vật** thì bàn tay luôn hiện, đặt ở điểm cầm.
- Nhân vật **không cầm gì** thì bàn tay ẩn khi nghỉ (`hidden`). Bàn tay chỉ hiện trong các hình thái cần tay (vẫy, chỉ, chào), ở cạnh má hoặc trước bụng.

---

## 1. Khung vẽ (canvas)

| Thông số | Giá trị | Ghi chú |
|---|---|---|
| viewBox mỗi nhân vật | `0 0 220 300` | Tỉ lệ khung **11 : 15** (rộng : cao) |
| Trục giữa nhân vật | `x = 110` | Nhân vật đối xứng quanh trục này (trừ đạo cụ) |
| Đường mặt đất | `y = 268` | Tâm 2 bàn chân nằm trên đường này |
| Nền | Trong suốt | Không vẽ nền trong file nhân vật |
| Vùng an toàn | `x 20–200`, `y 15–275` | Đạo cụ, hào quang không vượt quá |
| Sheet ghép nhiều nhân vật | Mỗi ô rộng 220, xếp ngang `translate(i*220, 0)` | |

## 2. Nét viền (outline)

| Cấp nét | Độ dày | Dùng cho |
|---|---|---|
| **Nét chính** | **3.5** | Đầu, thân, tóc, hào quang, khối lớn |
| Nét phụ | 3.0 | Tay, tai, đạo cụ (gậy, bình), chân thú |
| Nét chi tiết | 2.5 | Cổ áo, vương miện, thắt lưng, viền trang trí |
| Nét mảnh | 2.0 – 2.6 | Mắt nhắm, miệng, lông mày nhỏ, lông |

- Màu viền: **`#2b2b2b`** (đen than, không dùng đen tuyệt đối).
- `stroke-linejoin="round"` và `stroke-linecap="round"` cho **mọi** nét.
- Hoa văn bên trong (kẻ ô áo, nếp váy) **không** dùng màu viền, mà dùng tông đậm hơn của màu nền hoặc vàng `#f2c14e`, dày 2–2.5.
- Không đổ bóng, không gradient trên nhân vật (chỉ hào quang được có 2 tông).

## 3. Tỉ lệ cơ thể

```
          ┌─────┐  y ≈ 63   đỉnh đầu
          │ ĐẦU │  tâm y = 100, bán kính 37  (Ø 74)
          └─────┘  y ≈ 137
        ┌─────────┐ y = 140  vai (đỉnh thân)
        │         │
        │  THÂN   │ rộng 80 (nửa = 40), cao 126
        │         │
        └─────────┘ y = 266  gấu áo
          ●     ●   y = 268  bàn chân
```

| Thông số | Giá trị | Tỉ lệ |
|---|---|---|
| Chiều cao nhân vật (đỉnh đầu → đất) | ≈ 205 | 100% |
| Đường kính đầu | 74 (r = 37) | ≈ **36%** chiều cao |
| Tâm đầu | `(110, 100)` | |
| Thân: đỉnh / đáy | `y = 140` / `y = 266` | Cao 126 |
| Thân: nửa bề rộng | **40** (dáng chuẩn) · **42** (dáng to: heo, đại hán) | |
| Đầu : thân (chiều cao) | 74 : 126 ≈ **1 : 1.7** | |
| Rộng đầu : rộng thân | 74 : 80 ≈ **0.93** | Đầu gần bằng thân, tạo dáng "hạt đậu" |
| Rộng : cao của thân | 80 : 126 ≈ **0.63** | |
| Đầu chồng lên thân | Đầu che đỉnh thân ~ 3px | Không có cổ |
| Biến thể đầu to (thú) | r = 39–40 | Khỉ, heo |

### 3.1 Công thức thân "hạt đậu"

Thân là một hình viên nhộng có vai hơi vồng, hai bên phình nhẹ, đáy bo tròn:

```
M cx-h, top
Q cx-h-6, bottom-30   cx-h+2, bottom-6
Q cx-h+6, bottom      cx-h+16, bottom
H cx+h-16
Q cx+h-6, bottom      cx+h-2, bottom-6
Q cx+h+6, bottom-30   cx+h, top
Q cx, top-14          cx-h, top  Z
```
(`h` = nửa bề rộng, `top = 140`, `bottom = 266`). Không vẽ tay áo hay cánh tay riêng, chỉ có bàn tay tròn.

### 3.2 Chân và tay

| Bộ phận | Hình | Kích thước | Vị trí |
|---|---|---|---|
| Bàn chân | 2 ellipse, tô `#2b2b2b`, không viền | rx 12, ry 5 | `(cx ± 14, 268)` |
| Bàn tay | Tròn, tô màu da, viền 3 | r 7 | Tay cầm đạo cụ: `(158–160, 186–192)` |
| Tay giơ (chào, ấn) | Chữ nhật bo, viền 3 | 20 × 30, rx 9 | Bên phải, ngang cằm `y ≈ 132–162` |

## 4. Khuôn mặt

Toạ độ tính từ **tâm mặt** `(cx, fy)`, với `fy = tâm đầu + 4…6` (ví dụ đầu ở y = 100 thì mặt ở y = 104–106).

| Chi tiết | Thông số |
|---|---|
| Khoảng cách 2 mắt | `cx ± 13` (khỉ: ± 12, heo: ± 14) |
| **Mắt nhắm (mặc định)** | Cung cong lên, rộng 12, cao 6: `M x-6,fy+1 Q x,fy-5 x+6,fy+1`, nét 2.6 |
| Mắt mở | Chấm tròn r 4.2 + điểm sáng trắng r 1.3 lệch (+1.2, −1.3) |
| Mắt giận (võ tướng) | Chấm r 3.8 + lông mày xéo dày 4, từ ngoài vào trong dốc xuống |
| Má hồng | Ellipse rx 6, ry 3.5, `#f7a8a8`, opacity 0.8, ở `(cx ± 18, fy + 10)` |
| Miệng cười | `M cx-5,fy+14 Q cx,fy+18 cx+5,fy+14`, nét 2.4 |
| Miệng thẳng | Gạch ngang dài 8 tại `fy + 15` |
| Không vẽ | Mũi người (chỉ vẽ mõm cho thú), lông mi, lông mày (trừ khi có cảm xúc mạnh) |

## 5. Bảng màu

| Nhóm | Màu | Mã |
|---|---|---|
| Viền | Đen than | `#2b2b2b` |
| Da người | Hồng kem | `#fde6d4` |
| Da khỉ / mặt thú nhạt | Đào | `#f4c7a5` |
| Lông khỉ | Nâu | `#b5733c` |
| Da heo | Hồng | `#f7c1c1` · mõm `#f4a3a8` |
| Má hồng | Hồng phấn | `#f7a8a8` |
| Vàng kim (vương miện, viền, đầu gậy) | | `#f2c14e` |
| Hào quang | Ngoài `#f4d27a` · trong `#f9e3a6` | |
| Đỏ (gậy, yên, dây) | | `#c0392b` |
| Đỏ cà sa | | `#d9543a` / `#c8452e` |
| Cam | Sáng `#f2a93b` · đậm `#e27a24` · nhạt `#e9a23b` | |
| Xanh navy | | `#2f3e6b` |
| Xanh tóc Phật | | `#33407a` · chấm `#6b79b8` |
| Xanh lục ngọc | Áo `#3f7d6e` · vạt dưới `#2f5f54` | |
| Trắng áo | | `#fbfaf4` · ngựa `#fbfaf6` |
| Xanh nhạt (dải lụa, bình) | | `#9cc9e8` · `#e9f3fb` |
| Tóc đen | | `#1f1f1f` |
| Tóc/râu đỏ | | `#a6472b` · nét xoăn `#7a2f1a` |
| Gỗ (cán gậy, thắt lưng) | | `#8a5a34` · đậm `#7a3d1c` |
| Kim loại | | `#9aa3ad` · `#c9ced4` |
| Lá cây | | `#8cc76a` · viền `#4d8a3a` |
| Sen | | `#f7b6c8` · `#f9c6d4` |

Quy tắc: mỗi nhân vật dùng **1 màu chủ đạo cho thân + 1 màu nhấn + vàng kim**. Không quá 5 màu cho phần áo.

## 6. Đạo cụ

| Thông số | Giá trị |
|---|---|
| Vị trí cán | Bên phải nhân vật, `x = 158–160`, thẳng đứng |
| Chiều dài | Từ `y ≈ 34–50` (đỉnh) tới `y = 268` (chạm đất) |
| Độ rộng cán | 6 (gỗ) – 8 (gậy kim loại), bo tròn hai đầu |
| Đầu đạo cụ | Nằm trong vùng `y 18–52`, rộng tối đa 36 |
| Bàn tay cầm | Vẽ **sau** cán, che lên cán ở `y ≈ 186–192` |
| Đạo cụ nhỏ cầm tay (bình, quạt) | Xem mục 6.1 |

### 6.1 Đồ vật cầm/nắm trong tay: giới hạn kích thước

Đồ vật nhỏ cầm trong tay (bóng đèn, bình, sách, quạt, cốc, điện thoại, hoa...) phải **nhỏ hơn hẳn cái đầu** để mắt người xem dừng ở khuôn mặt trước, nhưng **không được quá nhỏ**. Đồ vật quá nhỏ sẽ bị bàn tay lấn át, người xem không nhận ra đó là gì, và cũng không còn cách nào để đánh giá nó có cân đối với nhân vật hay không.

| Quy tắc | Giá trị |
|---|---|
| **Giới hạn trên** | Cạnh lớn nhất (cao hoặc rộng, tính cả viền và phần trang trí như cành lá, nút, quai) **≤ 2/3 đường kính đầu = 2/3 × 74 ≈ 49px** |
| **Giới hạn dưới** | Cạnh lớn nhất **≥ 2 lần đường kính bàn tay = 2 × 16 = 32px** (≈ 0.43 đầu) |
| **Khoảng hợp lệ** | **32–49px**, tức 0.43–0.66 đường kính đầu |
| Thân chính lộ ra | Phần thân chính (thân bình, bầu đèn, gáy sách...) rộng **≥ 20px** (lớn hơn bàn tay) và **ít nhất 70%** đồ vật không bị bàn tay che |
| Không tính vào kích thước | Quầng sáng, tia sáng, hơi nước... (hiệu ứng mờ, không viền) |
| Cách thu nhỏ | Vẽ ở cỡ dễ vẽ rồi bọc trong `<g class="keep-stroke" transform="translate(x y) scale(k) translate(-x -y)">`, với (x, y) là điểm tay cầm. Lớp `keep-stroke` giữ nét viền đúng 3px khi thu nhỏ (hàm `wrap()` đã có sẵn CSS cho lớp này) |
| Vị trí | Đáy đồ vật chạm đỉnh bàn tay. Tay giơ cầm thì đồ vật nằm cạnh má, không che mặt |

| Đánh dấu để đo | Bọc đồ vật trong nhóm có `class="prop"` và `data-prop="ten-do-vat"` (dùng chung với `keep-stroke`: `class="keep-stroke prop"`) |

Ví dụ chuẩn (đo bằng `measure_props.py`):

| Nhân vật | Đồ vật | Kích thước | So với đầu | So với bàn tay |
|---|---|---|---|---|
| Edison | Bóng đèn | 22 × 37px | 0.50 | 2.3 lần |
| Quan Âm | Bình cam lồ + cành dương liễu | 24 × 47px | 0.63 | 2.9 lần |

Đồ vật có chi tiết mảnh vươn ra (cành lá, dây, cán) nên ở nửa trên của khoảng (40–49px) để thân chính vẫn đủ to. Đồ vật gọn, đặc (bóng đèn, quả táo) có thể ở nửa dưới (32–40px).

### 6.2 Cách tự đánh giá độ cân đối

Đừng chỉ nhìn bằng mắt. Làm đủ 3 bước:

1. **Đo bằng số:** chạy `python3 scripts/measure_props.py <file.svg>`. Script in kích thước thật (đã tính phép thu phóng và nét viền), tỉ lệ so với đầu và bàn tay, rồi báo `OK`, `QUÁ NHỎ` hoặc `QUÁ TO`. Chỉ dừng khi mọi đồ vật đều `OK`.
2. **Thử ở cỡ nhỏ:** xem PNG ở cỡ khung gốc 220 × 300 (hoặc thu nhỏ một nửa) như khi đặt cạnh các nhân vật khác trong sheet. Phải nhận ra ngay đó là vật gì. Nếu phải nhìn kĩ mới thấy thì đồ vật đang quá nhỏ.
3. **So độ nổi bật:** khuôn mặt vẫn phải là điểm nhìn đầu tiên. Đồ vật nên nổi bật hơn chi tiết nhỏ như nút áo, vương miện, nhưng kém hơn cái đầu.

**Ngoại lệ:** vũ khí và gậy dài chạm đất (gậy Như Ý, tích trượng, cào, xẻng) không theo giới hạn này mà theo bảng ở trên: cán dài tới mặt đất, phần đầu rộng tối đa 36px.

## 7. Phụ kiện đầu và hào quang

| Loại | Thông số |
|---|---|
| Hào quang tròn | Tâm `(110, 98)`, r 64 viền 3.5 + vòng trong r 56 không viền |
| Hào quang toàn thân | Hình giọt nước từ `y = 30` tới `y = 240`, rộng ~124, lớp trong lùi 12 |
| Vương miện nhỏ | Đặt ở đỉnh đầu `y ≈ 40–60`, rộng ~32, có 1 hạt đỏ r 3 |
| Mũ năm cánh | 5 cánh ở `x = 82, 96, 110, 124, 138`, cao 18/24/28/24/18, mỗi cánh 1 hạt đỏ r 2.6 |
| Vòng kim cô | Cung cong qua trán, vẽ 2 lớp (đen dày 10, vàng dày 6) |
| Tóc xoăn | Chuỗi 9 hình tròn r 11 bám theo nửa trên đầu |
| Tai thú | Tam giác (heo) hoặc tròn r 12 (khỉ), vẽ **trước** đầu |

## 8. Thứ tự lớp (từ dưới lên)

1. Hào quang
2. Đuôi, đạo cụ dài (cán gậy)
3. Bàn chân
4. Thân
5. Hoa văn áo, vạt áo, cổ áo
6. Thắt lưng, chuỗi hạt
7. Bàn tay
8. Tai
9. Đầu
10. Tóc, râu, mũ, vương miện
11. Mặt: mắt, má, miệng

## 9. Biến thể thú bốn chân (tham chiếu: Bạch Long Mã)

| Bộ phận | Thông số |
|---|---|
| Thân | Ellipse tâm `(100, 176)`, rx 62, ry 38 |
| Chân | 4 chữ nhật 16 × 56, rx 6, tại `x = 62, 82, 118, 138`; móng 18 × 14 màu `#555` |
| Cổ | Khối hình thang từ thân lên đầu, nghiêng ~25° |
| Đầu | Thuôn dài theo chiều ngang, ~66 × 50, hướng sang phải |
| Mắt | Mắt nhắm cười như người, má hồng nhỏ |
| Đuôi, bờm | Màu kem `#efe2b8`, viền 3.5 |
| Chạm đất | Đáy móng ở `y ≈ 258–262` |

## 10. Quy trình dựng nhân vật mới

1. Xác định **3 dấu hiệu nhận diện**: kiểu đầu/tóc/mũ, màu áo, đạo cụ.
2. Giữ nguyên khung: đầu r 37 tại (110, 100), thân 80 × 126, chân ở y = 268.
3. Chỉ đổi: màu thân, hoa văn áo, phụ kiện đầu, đạo cụ, cảm xúc mặt.
4. Mặc định mắt nhắm cười. Chỉ mở mắt hoặc nhíu mày khi tính cách cần.
5. Kiểm tra silhouette: tô đen toàn bộ hình mà vẫn nhận ra nhân vật.
6. Xuất file:
   - SVG: `NN-ten-nhan-vat.svg` (viewBox 220 × 300)
   - PNG nền trong suốt, phóng 4 lần thành **880 × 1200**:
     ```bash
     "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars --force-device-scale-factor=4 --window-size=220,300 --default-background-color=00000000 --screenshot=out.png file:///đường/dẫn/file.svg
     ```
7. Mỗi thẻ SVG không được khai báo trùng thuộc tính (ví dụ hai lần `stroke-width`), nếu không trình duyệt sẽ báo lỗi.

## 11. Mẫu SVG khởi đầu

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="220" height="300" viewBox="0 0 220 300">
  <!-- 2. đạo cụ -->
  <rect x="157" y="44" width="6" height="224" rx="3" fill="#8a5a34" stroke="#2b2b2b" stroke-width="3" stroke-linejoin="round"/>
  <!-- 3. chân -->
  <ellipse cx="96" cy="268" rx="12" ry="5" fill="#2b2b2b"/>
  <ellipse cx="124" cy="268" rx="12" ry="5" fill="#2b2b2b"/>
  <!-- 4. thân hạt đậu (h = 40) -->
  <path d="M70 140 Q64 236 72 260 Q76 266 86 266 H134 Q144 266 148 260 Q156 236 150 140 Q110 126 70 140 Z"
        fill="#3f7d6e" stroke="#2b2b2b" stroke-width="3.5" stroke-linejoin="round"/>
  <!-- 7. tay -->
  <circle cx="160" cy="190" r="7" fill="#fde6d4" stroke="#2b2b2b" stroke-width="3"/>
  <!-- 9. đầu -->
  <circle cx="110" cy="100" r="37" fill="#fde6d4" stroke="#2b2b2b" stroke-width="3.5"/>
  <!-- 11. mặt -->
  <path d="M91 105 Q97 99 103 105 M117 105 Q123 99 129 105" fill="none" stroke="#2b2b2b" stroke-width="2.6" stroke-linecap="round"/>
  <ellipse cx="92" cy="114" rx="6" ry="3.5" fill="#f7a8a8" opacity="0.8"/>
  <ellipse cx="128" cy="114" rx="6" ry="3.5" fill="#f7a8a8" opacity="0.8"/>
  <path d="M105 118 Q110 122 115 118" fill="none" stroke="#2b2b2b" stroke-width="2.4" stroke-linecap="round"/>
</svg>
```
