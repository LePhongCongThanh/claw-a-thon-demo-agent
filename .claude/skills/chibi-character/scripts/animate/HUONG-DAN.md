# Plugin Chibi Character cho Adobe Animate

Plugin dựng nhân vật chibi thành MovieClip có từng bộ phận trên layer riêng, rồi chèn các hình thái chuyển động bằng một cú bấm.

## Cài đặt (macOS)

```bash
./install.sh
```

Lệnh này chép thư mục `ChibiCharacter/` và 7 lệnh `Chibi - ….jsfl` vào `Configuration/Commands` của mọi bản Animate tìm thấy. Khởi động lại Animate, các lệnh sẽ nằm trong menu **Commands**.

### Bật panel (không bắt buộc)

Panel có các nút giống mockup (Run rẩy, Gật đầu, Lắc đầu, Giật mình, Đi bộ, Động tác riêng, Thêm nhân vật):

```bash
./install.sh --panel
```

Panel chưa được ký số, nên Animate chỉ nạp khi bật chế độ cho phép extension chưa ký (PlayerDebugMode) của Adobe CEP. Đây là thay đổi cài đặt bảo mật trên máy bạn, nên bạn tự quyết định và tự chạy (số `11` là phiên bản CEP của Animate 2021 trở lên):

```bash
defaults write com.adobe.CSXS.11 PlayerDebugMode 1
```

Sau đó mở panel ở **Window > Extensions > Chibi Character**. Nếu không muốn bật chế độ này, dùng các lệnh trong menu Commands, chức năng giống hệt.

## Cách dùng

1. **Commands > Chibi - Thêm nhân vật**, nhập mã (ví dụ `08-edison`). Plugin tạo MovieClip `chibi_08-edison`. Bên trong có mỗi bộ phận là một layer (`dau`, `than`, `tay`, `do-vat`, `chan-trai`, `chan-phai`...), mỗi bộ phận là một Graphic symbol đã đặt sẵn điểm xoay.
2. Chọn nhân vật trên sân khấu, chạy một lệnh chuyển động. Plugin vào trong symbol, nối đoạn chuyển động vào cuối timeline, và gắn frame label trùng mã chuyển động (`run-ray`, `gat-dau`, `di-bo`...) trên layer `nhan`. Có thể gọi `gotoAndPlay("di-bo")` theo nhãn.
3. Chèn nhiều chuyển động liên tiếp: mỗi đoạn mới bắt đầu bằng tư thế nghỉ, nên các đoạn không dính tư thế của nhau.

## Bảng chuyển động

| Nút | Khung khoá | Kiểu khoá |
|---|---|---|
| Run rẩy | 0·2·4·6·8 | giữ |
| Gật đầu | 0·3·6·9 | giữ |
| Lắc đầu | 0·3·6·9 | giữ |
| Giật mình | 0·2·4·7·10 | giữ |
| Đi bộ | chu kỳ 20 (khung 20 trùng khung 0) | tween |

Động tác riêng:

| Nhân vật | Động tác | Kiểu khoá |
|---|---|---|
| Quan Âm | Rảy nước cam lồ | tween |
| Như Lai | Phát hào quang | tween |
| Tôn Ngộ Không | Xoay gậy | tween |
| Đường Tăng | Rung tích trượng | giữ |
| Trư Bát Giới | Rung bụng cười | giữ |
| Sa Tăng | Dậm xẻng | tween |
| Bạch Long Mã | Hí vang | tween |
| Thomas Edison | Bật đèn | giữ |

## Xem trước không cần Animate

Mở `preview.html` bằng trình duyệt. Trang này dùng đúng dữ liệu khung khoá của plugin. Thêm `?strip=08-edison:bat-den` vào đường dẫn để xem từng khung khoá đặt cạnh nhau.

## Lưu ý

- Plugin được viết theo API JSFL của Animate nhưng **chưa được chạy thử trong Animate thật**. Nếu một lệnh báo lỗi, mở **Window > Output** để xem thông báo `Chibi: …` rồi gửi lại để sửa.
- Mỗi file bộ phận có 2 điểm mốc gần như vô hình (độ đục 1%) ở góc khung 220×300. Plugin dùng chúng để đặt các bộ phận khớp nhau, nên đừng xoá chúng trong symbol.
- Muốn nhân vật to hơn, scale instance `chibi_…` trên sân khấu. Đừng scale bên trong symbol.
