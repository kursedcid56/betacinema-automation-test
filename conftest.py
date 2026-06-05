import pytest
import os
from playwright.sync_api import sync_playwright

from utils import LINK_PHIM, _xu_ly_popup_khu_vuc

@pytest.fixture(scope="session")
def setup_page():
    print("\n\n[=== BẮT ĐẦU KHỞI TẠO PHIÊN KIỂM THỬ PLAYWRIGHT ===]")
    
    thumuc_hientai = os.path.dirname(os.path.abspath(__file__))
    duong_dan_profile = os.path.join(thumuc_hientai, "PlaywrightProfile")

    playwright = sync_playwright().start()
    
    # Sử dụng persistent context
    browser = playwright.chromium.launch_persistent_context(
        user_data_dir=duong_dan_profile,
        headless=False,
        args=["--start-maximized", "--disable-notifications", "--disable-blink-features=AutomationControlled"],
        no_viewport=True,
        channel="chrome" # Dùng bản Chrome có sẵn trên máy
    )
    
    page = browser.pages[0] if len(browser.pages) > 0 else browser.new_page()
    page.set_default_timeout(10000)
    
    # Cấu hình auto-dismiss alert và lưu lại alert cuối cùng
    page.last_alert_msg = None
    def handle_dialog(dialog):
        page.last_alert_msg = dialog.message
        dialog.accept()
    page.on("dialog", handle_dialog)

    page.goto("https://betacinemas.vn/home.htm", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    # Xử lý popup chọn khu vực nếu xuất hiện
    _xu_ly_popup_khu_vuc(page)

    # Kiểm tra đăng nhập bằng cách xem nút Đăng Nhập có còn không
    try:
        nut_dang_nhap = page.locator("a:has-text('Đăng nhập'), a:has-text('Đăng ký'), a[href*='dang-nhap']")
        if nut_dang_nhap.count() == 0 or not nut_dang_nhap.first.is_visible(timeout=3000):
            print("-> Đã nhận diện Profile đăng nhập. Bắt đầu test!")
        else:
            raise Exception("Chưa đăng nhập")
    except:
        print("\n" + "="*55)
        print("🛑 KHÔNG TÌM THẤY TÀI KHOẢN ĐĂNG NHẬP!")
        print("Trình duyệt đang mở! Hãy thao tác Đăng nhập ngay trên Chrome.")
        print("Bot sẽ đứng chờ bạn tối đa 60 giây...")
        print("="*55 + "\n")
        
        try:
            page.wait_for_selector("a:has-text('Đăng xuất'), a:has-text('Xin chào')", timeout=60000)
            print("\n-> Đã nhận diện bạn đăng nhập xong! Bot tiếp tục chạy.")
        except:
            print("\n-> Đã hết 60 giây chờ! Bot sẽ đi tiếp nhưng có thể sẽ báo SKIPPED.")

    yield page

    print("\n[!] Đã test xong toàn bộ kịch bản. Đóng trình duyệt...")
    browser.close()
    playwright.stop()
