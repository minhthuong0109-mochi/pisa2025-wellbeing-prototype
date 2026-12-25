# App ưu tiên tiếp cận hỗ trợ học sinh

App này đi kèm đề án tốt nghiệp sử dụng dữ liệu PISA 2025 Việt Nam. App cho xem thử: nếu chỉ gặp được một số lượng học sinh nhất định, nên gặp những em nào trước.

Kết quả đã được tính sẵn trong đề án. App chỉ đọc và hiển thị lại, không chạy lại mô hình.
**Xem app trực tiếp, không cần cài đặt:** https://pisa2025-wellbeing.streamlit.app/
*(Nếu app đang tạm nghỉ, bấm nút đánh thức trên màn hình và đợi một chút.)*

## Cách chạy

Máy cần có Python, nên dùng bản 3.12.

**Bước 1. Tải code về**

Trên trang GitHub này, bấm **Code**, chọn **Download ZIP**, rồi giải nén.

**Bước 2. Mở Terminal và vào thư mục vừa giải nén**

Trên Windows thì mở Command Prompt. Gõ `cd`, thêm một dấu cách, kéo thư mục vào cửa sổ rồi nhấn Enter. Thư mục đúng là thư mục có file `app.py`.

**Bước 3. Cài thư viện** (chỉ cần làm lần đầu)

```
python -m pip install -r requirements.txt
```

**Bước 4. Chạy app**

```
python -m streamlit run app.py
```

Trình duyệt sẽ tự mở app. Nếu không, vào địa chỉ http://localhost:8501.

Nếu máy báo không tìm thấy lệnh `python`, thay bằng `python3`. Muốn tắt app, quay lại Terminal và nhấn Control + C.

## App có gì

- **Trang chủ:** giới thiệu ngắn về app.
- **Danh sách gặp:** danh sách học sinh được ưu tiên và số lượt gặp ở từng vùng.
- **Nên hỏi gì trước:** những yếu tố khiến mô hình xếp một em lên trước, và gợi ý chủ đề mở đầu buổi gặp.
- **Chia suất giữa các vùng:** so sánh hai cách chia, gồm chọn theo điểm trên toàn bộ học sinh và chia theo số học sinh của mỗi vùng.

Thanh bên trái dùng để đổi tỷ lệ học sinh được gặp (5%, 10%, 15%, 20%) và đổi cách chia suất. Các hình trong đề án dùng mức 10% và cách chọn theo điểm.

## Trong thư mục có gì

- `app.py`: file để chạy app
- `views`: code của từng trang
- `core`: phần đọc dữ liệu và các thành phần dùng chung
- `data`: kết quả đã tính sẵn, gồm 7.217 học sinh ở 195 trường
- `requirements.txt`: danh sách thư viện cần cài

Dữ liệu lấy từ bộ PISA 2025 do OECD công bố. Mã học sinh trong app là mã thay thế, không phải mã gốc.

## Lưu ý khi đọc kết quả

- "Hài lòng thấp" nghĩa là học sinh tự chấm mức hài lòng với cuộc sống từ 0 đến 4 trên thang 10. Đây không phải chẩn đoán, và không có nghĩa là em chắc chắn cần hỗ trợ.
- Phần giải thích cho biết mô hình dựa vào đâu để xếp hạng, không phải nguyên nhân khiến học sinh kém hài lòng.
- App là bản thử nghiệm phục vụ nghiên cứu, chưa được dùng ở trường nào.
