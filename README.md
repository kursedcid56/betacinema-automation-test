# BetaCinema Automated Testing Project 🎬

Dự án kiểm thử tự động toàn diện cho website đặt vé xem phim BetaCinema. 
Sử dụng **Python**, **Playwright** và **Pytest** để thực hiện Automation Test, đồng thời tích hợp báo cáo **Allure Report**.

Dự án bao gồm tổng cộng **38 Test Cases** bao phủ 3 luồng chức năng chính và tích hợp các kịch bản kiểm thử bảo mật (Săn lỗi / Bug Hunting) nâng cao. Phát hiện thành công **4 Bug nghiêm trọng**.

---

## 🚀 Cấu trúc dự án
Dự án được chia thành 3 Test Suites chính tương ứng với 3 chức năng:

1. `test_01_dat_ve.py` (12 Test Cases): Kiểm thử quy trình chọn ghế, kiểm tra bộ đếm thời gian và phát hiện các lỗ hổng bypass client-side (vượt giới hạn ghế, chọn ghế đã bán, đóng băng session).
2. `test_02_dich_vu.py` (13 Test Cases): Kiểm thử quy trình mua bắp nước (Combo), kiểm tra tính toán tổng tiền và phát hiện lỗ hổng tràn số (Integer Overflow).
3. `test_03_tra_cuu.py` (13 Test Cases): Kiểm thử bộ lọc, chức năng tìm kiếm lịch chiếu phim, chuyển tab và phát hiện các lỗ hổng bảo mật Web (SQL Injection, XSS, Information Disclosure).

*File tiện ích:*
- `utils.py`: Chứa các hàm hỗ trợ dùng chung (khởi tạo browser, tìm ghế trống, bypass popup, tính tổng tiền...).
- `conftest.py`: Cấu hình Pytest và Playwright fixture.

---

## 🛠 Hướng dẫn cài đặt

**1. Cài đặt Python 3.10+** (nếu chưa có).

**2. Tạo môi trường ảo (Virtual Environment):**
```bash
python -m venv venv
```

**3. Kích hoạt môi trường ảo:**
- Trên Windows:
  ```bash
  venv\Scripts\activate
  ```
- Trên macOS/Linux:
  ```bash
  source venv/bin/activate
  ```

**4. Cài đặt thư viện phụ thuộc:**
```bash
pip install -r requirements.txt
```

**5. Cài đặt Playwright Browsers:**
```bash
playwright install chromium
```

---

## 🎯 Hướng dẫn chạy Test

**Chạy toàn bộ 38 Test Cases:**
```bash
pytest -v -s
```

**Chạy riêng một chức năng (Ví dụ: Đặt vé):**
```bash
pytest test_01_dat_ve.py -v -s
```

**Chạy riêng một Test Case (Ví dụ: Bug Tràn số Combo):**
```bash
pytest test_02_dich_vu.py::TestDichVuPlaywright::test_15_bug_tran_so_combo -v -s
```

---

## 📊 Hướng dẫn xuất Báo cáo Allure

**Bước 1: Chạy test và xuất file kết quả thô**
*(Nhớ xóa thư mục kết quả cũ trước khi chạy để tránh bị trộn dữ liệu)*
```bash
rm -rf allure-results
pytest --alluredir=allure-results -v -s
```

**Bước 2: Cài đặt Allure Commandline**
Nếu máy chưa có Allure CLI, tải về từ [Allure GitHub Releases](https://github.com/allure-framework/allure2/releases), giải nén và thêm vào biến môi trường PATH.

**Bước 3: Xem báo cáo trên Web**
```bash
allure serve allure-results
```
*(Nếu bạn để chung Allure trong project, có thể gọi trực tiếp file thực thi: `.\allure-2.27.0\bin\allure.bat serve allure-results`)*
