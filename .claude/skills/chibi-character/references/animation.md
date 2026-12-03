# Hình thái chuyển động và plugin Adobe Animate

Mỗi nhân vật được tách thành **bộ phận** (rig). Plugin Animate dựng mỗi bộ phận thành một layer có Graphic symbol riêng, rồi chèn các **hình thái** (chuyển động) bằng khung khoá. Có 5 hình thái chung cho mọi nhân vật, cộng thêm hình thái riêng theo tính cách từng nhân vật.

Mã nguồn:
- `scripts/gen_characters.py`: hình vẽ, nhãn bộ phận `P("...")`, bảng `RIG` (pivot), `FOLLOW`, `STATIC`
- `scripts/motions.py`: định nghĩa `GENERIC` và `SPECIFIC`, bộ giải khung khoá `resolve()`
- `scripts/build_animate_plugin.py`: đóng gói plugin, dữ liệu, file bộ phận, trang xem trước
- `scripts/animate/`: lõi `ChibiLib.jsfl`, panel CEP, `preview_template.html`, `install.sh`, `HUONG-DAN.md`

## 1. Bộ phận (rig)

Đánh dấu bằng `g.append(P("ten"))` ngay trước phần tử đầu tiên của bộ phận. Mọi thứ sau nhãn, cho tới nhãn kế tiếp, thuộc bộ phận đó. Thứ tự nhãn chính là thứ tự layer từ dưới lên, nên **một bộ phận phải là một đoạn liền** trong thứ tự vẽ. Nếu một chi tiết phải nằm sau thân nhưng lại cử động theo đầu (ví dụ tóc dài phía sau), hãy tách nó thành bộ phận riêng rồi cho nó đi theo (`FOLLOW`).

| Tên chuẩn | Nội dung | Pivot mặc định |
|---|---|---|
| `dau` | Tai, đầu, tóc, mũ, mặt | Cổ `(110, 137)` |
| `than` | Thân, cổ áo, hoa văn, chuỗi hạt | Giữa gấu áo `(110, 266)` |
| `chan-trai`, `chan-phai` | Mỗi bàn chân (hàm `feet()` tự gắn nhãn) | `(96, 268)`, `(124, 268)` |
| `tay` | Bàn tay (hoặc cánh tay giơ) | **Phải khai báo**: tâm bàn tay hoặc vai |
| `do-vat` | Đồ vật cầm tay, gậy | **Phải khai báo**: điểm tay nắm |
| `hao-quang` | Vầng hào quang | `(110, 98)` |
| `hoa-sen` | Bệ sen (đứng yên) | `(110, 262)` |
| `mat` | Mặt (nhân vật mới, `face_part()`), đi theo `dau` | Như `dau` |
| `bung`, `yen`, `anh-sang`... | Bộ phận riêng của nhân vật | Khai báo trong `RIG` |

- **Bộ phận đi theo** (`FOLLOW`): `toc-sau`→`dau`, `duoi`→`than`, `that-lung`→`than`, `yen`→`than`, `anh-sang`→`do-vat`, `tay-ao`→`tay`. Bộ phận đi theo dùng chung pivot và chuyển động với bộ phận chủ, rồi cộng thêm biến đổi riêng nếu có (ví dụ `anh-sang` đổi độ trong suốt khi bật đèn).
- **Bộ phận ẩn khi nghỉ** (`RIG[key]["hidden"]`, thường là `["tay"]`): không có trong hình tĩnh, độ đục 0 ở mọi chuyển động, trừ khi chuyển động đặt `"a"` cho nó. Độ đục `a` của bộ phận là giá trị tuyệt đối, ví dụ `"tay": {"a": 100, "r": -10}` để hiện và vẫy tay. Plugin Animate đặt sẵn alpha 0 cho bộ phận ẩn.
- **Bộ phận đứng yên** (`STATIC`): `hoa-sen`. Không bị ảnh hưởng bởi `@upper` hay `@all`.
- **BASE**: điểm tựa cả người, mặc định `(110, 268)`. Thú bốn chân đặt ở móng sau, ví dụ ngựa `(70, 262)`, để động tác chồm lên xoay quanh chân sau.
- Thú bốn chân: chia 4 chân thành 2 cặp chéo `chan-trai`, `chan-phai`, để động tác "Đi bộ" chung tự thành dáng đi nước kiệu.

## 2. Hình thái chung

| Mã | Nút | Khung khoá | Kiểu khoá | Cử động |
|---|---|---|---|---|
| `run-ray` | Run rẩy | 0·2·4·6·8 | giữ | Thân trên lệch ±1.5px, đầu nghiêng ±2° |
| `gat-dau` | Gật đầu | 0·3·6·9 | giữ | Đầu hạ 5px, nén dọc 4% |
| `lac-dau` | Lắc đầu | 0·3·6·9 | giữ | Đầu xoay ±9° |
| `giat-minh` | Giật mình | 0·2·4·7·10 | giữ | Nén → bật cao 14px, tay giơ → rơi xuống nảy → nghỉ |
| `di-bo` | Đi bộ | chu kỳ 20 | tween | Hai chân nhấc 7px so le, thân nhún 3px, lắc ±1.5° |

## 3. Hình thái riêng: cách thêm cho nhân vật mới

Mỗi nhân vật **bắt buộc có ít nhất 1, nên 2 động tác riêng** dựa trên dấu hiệu nhận diện của nó: một gắn với đồ vật cầm tay hoặc dấu hiệu, một gắn với tính cách. Thiếu thì `check_character.py` báo `LỖI`. Thêm vào `SPECIFIC["NN-ten"]` trong `motions.py`:

```python
"09-na-tra": {
    "xoay-vong-lua": {
        "label": "Xoay vòng lửa", "tween": True, "length": 19,
        "keys": [(i * 3, {"do-vat": {"r": i * 60}}) for i in range(7)],
    },
},
```

Biến đổi: `dx`, `dy` (px), `r` (độ, dương là theo chiều kim đồng hồ), `sx`, `sy` (tỉ lệ), `a` (độ đục 0–100). Đích có thể là tên một bộ phận (biến đổi quanh pivot của nó), `@upper` (mọi bộ phận trừ chân, quanh BASE) hoặc `@all` (quanh BASE).

Quy tắc để chuyển động trông đúng chất chibi:
- **Khung 0 luôn là tư thế nghỉ.** Ngoại lệ là trạng thái bắt đầu khác hẳn, ví dụ đèn đang tắt; plugin vẫn đưa mọi bộ phận về tư thế nghỉ trước khi áp khung 0.
- **Kiểu "giữ"** (nhảy khung, cách nhau 2–3 khung) hợp với động tác giật, rung, cười. **Kiểu "tween"** hợp với động tác mềm và có chu kỳ (đi, xoay, toả sáng).
- Xoay theo bước **không quá 90°** giữa hai khoá tween. Nên dùng bước 60°, vì Animate nội suy theo đường ngắn nhất và có thể quay ngược chiều.
- Biên độ nhỏ: đầu xoay ≤ 12°, nhún ≤ 6px, co giãn trong khoảng 0.92–1.1. Chibi đầu to, chỉ cần cử động nhỏ là đã rõ.
- Chuyển động có chu kỳ thì khoá cuối trùng khoá đầu, và `length` bằng khoá cuối cộng 1. Vòng lặp chạy từ 0 tới `length - 2`.

## 4. Đóng gói, kiểm tra, cài đặt

```bash
python3 .claude/skills/chibi-character/scripts/build_animate_plugin.py animate-plugin
```

Cách nhanh nhất là dùng `check_character.py`. Nó kiểm tra rig và dữ liệu chuyển động, rồi với `--strips` thì tự đóng gói plugin vào thư mục tạm và chụp dải khung của mọi hình thái (chung + riêng):

```bash
python3 .claude/skills/chibi-character/scripts/check_character.py 09-na-tra --strips <thư-mục>
python3 .claude/skills/chibi-character/scripts/check_character.py --all
```

| Mức | Bắt được |
|---|---|
| `LỖI` (thoát mã 1) | Phần tử trước nhãn `P()` đầu tiên, bộ phận lặp, thiếu `dau`/`than`, thiếu pivot, **chưa có hình thái riêng**, mã trùng hình thái chung, thiếu trường, khung khoá không bắt đầu ở 0 hoặc không tăng dần, khoá cuối ≥ `length`, bộ phận không tồn tại, thuộc tính lạ, xoay quá 90° giữa 2 khoá tween, hình thái không làm gì cử động |
| `LỖI`, chỉ nhân vật mới | Có `tay-ao` (cánh tay); bàn tay hiện sẵn mà không cầm đồ vật; nhân vật dáng người không dùng `face_part()` hoặc biểu cảm không đổi được mặt |
| `CẢNH BÁO` | Không có chân, nhân vật cũ không có tay, tay ẩn mà không hình thái riêng nào cho hiện, mới có 1 hình thái riêng, xoay quá 15° (trừ `do-vat`), dịch quá 20px, co giãn ngoài 0.85–1.15 |

Cũng có thể chụp tay từng dải khung bằng trang xem trước, vì nó dùng đúng dữ liệu của plugin:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
  --window-size=1500,420 --virtual-time-budget=2000 --screenshot=strip.png \
  "file://$PWD/animate-plugin/preview.html?strip=09-na-tra:xoay-vong-lua"
```

Những lỗi cần soi: bộ phận bị tách khỏi thân, điểm xoay sai (đồ vật quay quanh chỗ khác chỗ tay cầm), bộ phận đi theo không theo, độ trong suốt không đổi.

Cài đặt và cách dùng trong Animate: xem `animate-plugin/HUONG-DAN.md` (bản gốc ở `scripts/animate/HUONG-DAN.md`). Lõi JSFL **chưa được chạy thử trong Adobe Animate thật**. Khi người dùng báo lỗi từ Window > Output, hãy sửa `scripts/animate/ChibiLib.jsfl` rồi đóng gói lại.
