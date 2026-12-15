# Mini Cipher CLI

Công cụ mã hóa và giải mã văn bản / file nhỏ gọn viết bằng **Python**, chạy trực tiếp trên terminal và tự động ghi nhật ký thao tác ra file `.txt`.

**Tác giả:** Hoang

---

## Giới thiệu

**Mini Cipher CLI** được thiết kế theo hướng tối giản — gói gọn toàn bộ logic trong một file Python duy nhất để dễ đọc, dễ kiểm thử và dễ đưa lên GitHub. Chương trình hỗ trợ:

- Mã hóa và giải mã chuỗi văn bản trực tiếp trên dòng lệnh.
- Mã hóa file văn bản sang định dạng `.enc.txt` và giải mã ngược lại thành `.dec.txt`.
- Ẩn ký tự khi nhập khóa bí mật trên terminal bằng `getpass` (kèm phương án dự phòng nếu môi trường không hỗ trợ).
- Dẫn xuất khóa từ passphrase/key bất kỳ bằng `SHA-256` kết hợp mã hóa xác thực **Fernet** (khi có cài đặt `cryptography`), kèm cơ chế dự phòng nếu chạy môi trường tối giản.
- Ghi log mọi lần mã hóa / giải mã (thành công hoặc thất bại) kèm dấu thời gian vào file `cipher_activity.log.txt`.

---

## Cấu trúc thư mục

```text
mini-cipher-log/
├── cipher_tool.py          # Mã nguồn chính của chương trình
├── requirements.txt        # Thư viện phụ thuộc
├── .gitignore              # Loại trừ file log và file kết quả test cục bộ
├── README.md               # Tài liệu giới thiệu và hướng dẫn sử dụng
└── cipher_activity.log.txt # File log .txt được tạo tự động khi chạy
```

## Cài đặt
1. Clone repository về máy:
```text
git clone [https://github.com/](https://github.com/)<ten-github-cua-ban>/mini-cipher-log.git
cd mini-cipher-log
```
2. Cài đặt thư viện cần thiết (khuyên dùng):
```text
pip install -r requirements.txt
```
## Hướng dẫn sử dụng
Chạy chương trình bằng lệnh:
```text
python cipher_tool.py
```
<p><b>Sau khi menu hiện ra, chọn chức năng tương ứng:</b></p>

1. Mã hóa văn bản: Nhập chuỗi cần bảo vệ và khóa bí mật (ẩn ký tự khi gõ) để nhận bản mã.
2. Giải mã văn bản: Nhập bản mã và đúng khóa bí mật để khôi phục văn bản gốc.
3. Mã hóa file văn bản: Nhập đường dẫn file nguồn (ví dụ note.txt), chương trình tạo note.txt.enc.txt.
4. Giải mã file: Nhập đường dẫn file .enc.txt và khóa bí mật để xuất file .dec.txt.
5. Xem file log (.txt): Đọc nhanh lịch sử thao tác ngay trong terminal hoặc mở trực tiếp cipher_activity.log.txt.

## Lưu ý về nhật ký (Log) & Bảo mật
- File cipher_activity.log.txt chỉ lưu thời gian, chế độ (TEXT/FILE), hành động (ENCRYPT/DECRYPT), trạng thái (SUCCESS/FAILED) và độ dài/tên file — không ghi nội dung nhạy cảm hay khóa bí mật.
- Đã có sẵn .gitignore để bỏ qua cipher_activity.log.txt, *.enc.txt, *.dec.txt và các file tạm cục bộ trước khi đẩy code lên GitHub.

## Hướng phát triển tiếp theo
<p>[x] Dùng getpass để ẩn ký tự khi nhập khóa bí mật trên terminal.</p>
<p>[ ] Thêm chức năng xóa hoặc lọc nhật ký theo ngày/trạng thái ngay trong menu CLI.</p>
<p>[ ] Hỗ trợ mã hóa theo thư mục hoặc nhiều file cùng lúc thay vì từng file đơn lẻ.</p>
<p>[ ] Bổ sung tham số dòng lệnh (argparse) để chạy nhanh không cần qua menu tương tác.</p>
