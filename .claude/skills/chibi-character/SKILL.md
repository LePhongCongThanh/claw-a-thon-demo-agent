---
name: chibi-character
description: Vẽ nhân vật theo phong cách chibi "hạt đậu" (đầu tròn to, thân hình hạt đậu, viền đen dày, màu phẳng, mắt nhắm cười, má hồng) thành SVG và PNG nền trong suốt, nhất quán với bộ nhân vật Tây Du Ký và Edison đã có. Dùng skill này mỗi khi người dùng muốn vẽ, dựng, thêm, sửa một nhân vật hay linh vật dễ thương, kể cả khi họ chỉ nói "vẽ nhân vật X", "vẽ Edison", "thêm Na Tra vào bộ", "làm icon nhân vật", "chibi", "character SVG", hoặc gửi ảnh mẫu nhân vật và muốn vẽ lại cùng phong cách. Cũng dùng khi người dùng muốn nhân vật cử động, có hình thái hoặc động tác (run rẩy, gật đầu, lắc đầu, giật mình, đi bộ, động tác riêng), tách bộ phận để làm hoạt hình, hoặc làm và cập nhật plugin Adobe Animate cho các nhân vật này.
---

# Chibi character — vẽ nhân vật phong cách "hạt đậu"

Mục tiêu là mọi nhân vật mới **trông cùng một bộ** với những nhân vật đã vẽ: cùng khung, cùng tỉ lệ đầu–thân, cùng độ dày nét, cùng bảng màu. Người xem phải thấy chúng đứng cạnh nhau tự nhiên. Vì vậy số đo trong bản đặc tả được giữ cố định, còn cá tính nhân vật nằm ở **tóc/mũ, màu áo, đạo cụ và biểu cảm**.

## Tài nguyên

- `references/style-spec.md`: bản vẽ kĩ thuật đầy đủ (khung, nét viền, tỉ lệ, công thức thân, khuôn mặt, bảng màu, đạo cụ, thứ tự lớp, biến thể thú bốn chân, mẫu SVG). **Đọc trước khi vẽ.**
- `scripts/gen_characters.py`: mã dựng tất cả nhân vật hiện có cùng các helper `face()`, `body()`, `hand()`, `staff()`, `feet()`. Đây là ví dụ sống cho từng kiểu chi tiết (hào quang, tóc xoăn, mũ năm cánh, tay giơ cầm đồ vật, thú bốn chân).
- `scripts/render_png.sh`: chuyển SVG thành PNG nền trong suốt 880×1200 bằng Chrome headless.
- `references/animation.md`: bộ phận (rig), điểm xoay, hình thái chung và riêng, plugin Adobe Animate. **Đọc khi vẽ nhân vật mới** (để gắn nhãn bộ phận) và khi làm chuyển động.
- `scripts/motions.py`, `scripts/build_animate_plugin.py`, `scripts/animate/`: dữ liệu chuyển động, đóng gói plugin, lõi JSFL, panel, trang xem trước.
- `scripts/measure_props.py`: đo đồ vật cầm tay (nhóm có class `prop`) và báo OK, QUÁ NHỎ hoặc QUÁ TO theo khoảng 32–49px.

Nhân vật đã có trong script: `01-quan-am`, `02-nhu-lai`, `03-ngo-khong`, `04-duong-tang`, `05-bat-gioi`, `06-sa-tang`, `07-bach-long-ma`, `08-edison`.

## Quy trình

1. **Đọc** `references/style-spec.md`.
2. **Chọn 3 dấu hiệu nhận diện** của nhân vật (đầu/tóc/mũ, trang phục, đạo cụ) và nói ngắn cho người dùng biết. Nếu là nhân vật có thật hoặc nổi tiếng, chọn đặc điểm ai cũng nhận ra (ví dụ Edison: tóc bạc, vest thắt nơ, bóng đèn).
3. **Tìm nhân vật gần nhất** trong script để tái dùng cách vẽ: người cầm gậy → Đường Tăng/Sa Tăng; tay giơ cầm vật → Edison/Như Lai; thú → Bát Giới/Ngộ Không; thú bốn chân → Bạch Long Mã.
4. **Thêm khối nhân vật** vào `scripts/gen_characters.py` (sau nhân vật cuối, trước phần `RIG`), đánh số tiếp theo, ví dụ `09-na-tra`. Giữ khung chuẩn: đầu r 37 tại (110, 100), thân 80×126 (nửa rộng 40, dáng to 42), chân ở y = 268, viền `#2b2b2b` 3.5, vẽ theo đúng thứ tự lớp. **Gắn nhãn bộ phận** `g.append(P("dau"))`, `P("than")`, `P("tay")`, `P("do-vat")`... trước từng bộ phận, và khai báo pivot của `tay`, `do-vat` (cùng bộ phận riêng nếu có) trong `RIG` (xem `references/animation.md`).
5. **Xuất file** vào thư mục `characters/` của dự án (hoặc nơi người dùng chỉ định):
   ```bash
   python3 .claude/skills/chibi-character/scripts/gen_characters.py characters 09-na-tra
   .claude/skills/chibi-character/scripts/render_png.sh characters/09-na-tra.svg
   ```
   Chạy không kèm mã nhân vật sẽ xuất lại tất cả và sheet Tây Du Ký `00-tat-ca.svg`.
6. **Đo đồ vật cầm tay** (nếu có): `python3 .claude/skills/chibi-character/scripts/measure_props.py characters/09-na-tra.svg`. Sửa tỉ lệ `scale` cho tới khi mọi đồ vật báo `OK`.
7. **Xem lại PNG** bằng cách đọc ảnh, ở cả cỡ lớn lẫn cỡ nhỏ như trong sheet: kiểm tra chồng lớp, chi tiết bị che, đồ vật có nhận ra ngay không, đạo cụ ra ngoài vùng an toàn (`x 20–200`, `y 15–275`), nét lệch phong cách. Sửa rồi xuất lại cho tới khi ổn.
8. **Thêm 1–2 hình thái riêng** cho nhân vật trong `SPECIFIC` của `scripts/motions.py`, dựa trên dấu hiệu nhận diện. Đóng gói lại plugin bằng `build_animate_plugin.py`, rồi chụp dải khung khoá ở `preview.html?strip=<mã>:<động-tác>` để kiểm tra (xem `references/animation.md`, mục 4).
9. **Gửi người dùng** file PNG (và SVG), kèm bảng ngắn mô tả 3 dấu hiệu và các hình thái riêng đã chọn.

## Lưu ý

- Một thẻ SVG không được có thuộc tính trùng (ví dụ hai lần `stroke-width`). Hàm `wrap()` trong script đã tự lọc, nên hãy luôn xuất qua script thay vì tự ghép chuỗi SVG.
- **Đồ vật cầm/nắm trong tay** (bóng đèn, bình, sách, quạt...) có cạnh lớn nhất trong khoảng **32–49px**: không quá 2/3 đường kính đầu, và không nhỏ hơn 2 lần bàn tay. Quá to thì đồ vật tranh chỗ với khuôn mặt. Quá nhỏ thì bị bàn tay lấn át, người xem không nhận ra và cũng không đánh giá được nó có cân đối hay không. Bọc đồ vật trong `<g class="keep-stroke prop" data-prop="...">` để nét viền không mảnh đi khi thu phóng và để script đo được. Gậy và vũ khí dài chạm đất là ngoại lệ. Chi tiết ở mục 6.1–6.2 của bản đặc tả.
- Không thêm gradient, đổ bóng hay chi tiết hiện thực. Phong cách mạnh nhờ khối đơn giản và nét đều.
- Mặc định mắt nhắm cười. Chỉ mở mắt hoặc nhíu mày khi tính cách nhân vật cần (khỉ tinh nghịch, võ tướng dữ).
- Khi người dùng góp ý làm thay đổi quy tắc chung (ví dụ "đầu to hơn nữa", "nét mảnh lại"), cập nhật `references/style-spec.md` để lần sau dùng luôn, và báo cho họ biết.
