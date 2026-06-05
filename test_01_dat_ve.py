import pytest
import allure
from utils import (
    vao_so_do_ghe, 
    _tim_ghe_trong, 
    _tim_ghe_lien_tiep,
    _click_tiep_tuc_neu_co, 
    _xu_ly_alert,
    _bo_chon_tat_ca_ghe
)

class TestDatVePlaywright:

    def _vao_trang_ghe_sach(self, page):
        """Vào trang chọn ghế và bỏ chọn tất cả ghế cũ từ TC trước."""
        if not vao_so_do_ghe(page):
            pytest.skip("Không vào được trang chọn ghế")
        _bo_chon_tat_ca_ghe(page)
    
    @allure.title("TC_01: Kiểm tra chức năng chọn ghế trống hợp lệ")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_01_chon_ghe_trong_hop_le(self, setup_page):
        page = setup_page
        print("\n[TC_01] Chọn 1 ghế trống hợp lệ (Luồng chuẩn)")
        self._vao_trang_ghe_sach(page)
            
        ghe_trong = _tim_ghe_trong(page)
        if not ghe_trong:
            pytest.skip("Không có ghế trống")
            
        seat_text = ghe_trong[0].inner_text().strip()
        ghe_trong[0].click(force=True)
        page.wait_for_timeout(2000)
        
        # Kiểm tra ghế đã chuyển trạng thái
        clicked_seat = page.locator(f".seat-cell:has-text('{seat_text}')").first
        classes = clicked_seat.get_attribute("class")
        assert any(c in classes.lower() for c in ["seat-process", "seat-pending", "choosing", "active", "seat-select"]), \
            "Ghế không chuyển sang trạng thái đang chọn"
        print("✓ PASS: Ghế đã chuyển sang trạng thái Đang Chọn")
        
        # Cleanup
        _bo_chon_tat_ca_ghe(page)



    @allure.title("TC_02: Kiểm tra ràng buộc giới hạn tối đa 8 ghế")
    @allure.severity(allure.severity_level.NORMAL)
    def test_02_chon_qua_so_luong_toi_da(self, setup_page):
        page = setup_page
        print("\n[TC_02] Chọn 9 ghế liên tiếp -> Kiểm tra hệ thống cảnh báo chặn")
        self._vao_trang_ghe_sach(page)
            
        ghe_trong = _tim_ghe_trong(page)
        if len(ghe_trong) < 9:
            pytest.skip("Không đủ ghế trống để test chọn > 8 ghế")
            
        # Lấy tên 9 ghế đầu tiên để click đích danh (tránh lỗi DOM nhảy cóc)
        ten_ghes = []
        for g in ghe_trong[:9]:
            ten_ghes.append(g.inner_text().strip())
            
        for i, ten_ghe in enumerate(ten_ghes):
            print(f"  -> Click chọn ghế {ten_ghe}")
            page.locator(f".seat-cell:has-text('{ten_ghe}')").first.click(force=True)
            page.wait_for_timeout(500)
            
            # Kiểm tra alert JS
            alert_msg = _xu_ly_alert(page)
            if alert_msg:
                if "tối đa" in alert_msg.lower() or "8" in alert_msg:
                    print(f"✓ PASS: Cảnh báo JS: '{alert_msg}' (ở ghế thứ {i+1})")
                    _bo_chon_tat_ca_ghe(page)
                    return
                
        # Kiểm tra xem hệ thống có âm thầm chặn không
        selected_seats = page.locator(".seat-select, .seat-process")
        so_chon = selected_seats.count()
        if so_chon <= 8:
            print(f"✓ PASS: Hệ thống chặn ở ghế thứ 9 (chỉ chọn được {so_chon} ghế)")
            _bo_chon_tat_ca_ghe(page)
            return
            
        pytest.fail("Lỗi: Cho phép chọn quá 8 ghế mà không cảnh báo!")

    @allure.title("TC_03: Kiểm tra bảo mật - can thiệp trạng thái ghế đã bán qua Client-side")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_03_chon_ghe_da_ban(self, setup_page):
        page = setup_page
        print("\n[TC_03] SĂN LỖI: Dùng JS biến ghế ĐÃ BÁN thành ghế TRỐNG để cướp vé")
        self._vao_trang_ghe_sach(page)
        
        ghe_da_dat = page.locator(".seat-sold")
        if ghe_da_dat.count() == 0:
            pytest.skip("Không có ghế nào đã đặt để test cướp ghế")
            
        ten_ghe = ghe_da_dat.first.inner_text().strip()
        print(f"  -> Tìm thấy ghế đã bán: {ten_ghe}")
        
        print("  -> Bơm JS biến ghế này thành ghế trống...")
        ghe_da_dat.first.evaluate("node => { node.classList.remove('seat-sold'); node.classList.add('seat-empty'); node.style.backgroundColor = '#fff'; }")
        page.wait_for_timeout(1000)
        
        print(f"  -> Click vào ghế {ten_ghe} vừa được hack...")
        ghe_da_dat.first.click(force=True)
        page.wait_for_timeout(2000)
        
        classes = ghe_da_dat.first.get_attribute("class")
        if "seat-select" in classes or "seat-process" in classes:
            print("  -> Frontend đã bị lừa, cho phép chọn ghế!")
            if _click_tiep_tuc_neu_co(page):
                page.wait_for_timeout(3000)
                if "thanh-toan" in page.url or "dich-vu" in page.url:
                    page.wait_for_timeout(8000)
                    pytest.fail(f"🔥 BUG TÌM THẤY: Cướp ghế {ten_ghe} thành công! Backend không kiểm tra lại trạng thái ghế!")
                else:
                    alert = _xu_ly_alert(page)
                    if alert:
                        print(f"✓ PASS: Backend chặn lại bằng thông báo: {alert}")
                    else:
                        print("✓ PASS: Backend đã chặn lại, không cho qua trang thanh toán.")
            else:
                print("✓ PASS: Không thể bấm tiếp tục.")
        else:
            print("✓ PASS: Frontend chặn, không cho phép chọn.")

    @allure.title("TC_04: Kiểm tra bảo mật - vượt giới hạn số ghế qua Client-side")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_04_bug_bypass_gioi_han_ghe(self, setup_page):
        page = setup_page
        print("\n[TC_04] SĂN LỖI: Vô hiệu hóa cảnh báo JS để chọn 12 ghế cùng lúc")
        self._vao_trang_ghe_sach(page)
        
        # Tắt hàm alert của trình duyệt để lách cảnh báo chặn
        page.evaluate("window.alert = () => { console.log('Bypass alert'); };")
        
        ghe_trong = _tim_ghe_trong(page)
        if len(ghe_trong) < 12:
            pytest.skip("Không đủ 12 ghế trống")
            
        ten_ghes = [g.inner_text().strip() for g in ghe_trong[:12]]
        print(f"  -> Cố tình chọn 12 ghế: {', '.join(ten_ghes)}")
        
        for ten_ghe in ten_ghes:
            page.locator(f".seat-cell:has-text('{ten_ghe}')").first.click(force=True)
            page.wait_for_timeout(200)
            
        selected = page.locator(".seat-select, .seat-process").count()
        print(f"  -> Hệ thống cho phép bôi đen {selected} ghế trên giao diện.")
        
        if selected > 8:
            print("  -> Bấm Tiếp tục xem Backend có chặn không...")
            if _click_tiep_tuc_neu_co(page):
                page.wait_for_timeout(3000)
                if "dich-vu" in page.url or "thanh-toan" in page.url:
                    page.wait_for_timeout(8000) # Đứng hình cho cô giáo xem
                    pytest.fail(f"🔥 BUG TÌM THẤY: Đã lách luật chọn được {selected} ghế (vượt giới hạn 8) và lọt qua được bước Thanh toán!")
                else:
                    print("✓ PASS: Backend chặn không cho qua trang thanh toán.")
            else:
                print("✓ PASS: Nút tiếp tục bị ẩn/khóa.")
        else:
            print("✓ PASS: JS nội bộ của web tự động un-select, không cho vượt 8 ghế.")

    @allure.title("TC_05: Kiểm tra xử lý khi không chọn ghế và bấm Tiếp tục")
    @allure.severity(allure.severity_level.NORMAL)
    def test_05_khong_chon_ghe_bam_tiep_tuc(self, setup_page):
        page = setup_page
        print("\n[TC_05] Không chọn ghế nào, bấm Tiếp tục")
        self._vao_trang_ghe_sach(page)
        
        nut = page.locator("a:has-text('TIẾP TỤC'), button:has-text('TIẾP TỤC')")
        for i in range(nut.count()):
            if nut.nth(i).is_visible():
                classes = nut.nth(i).get_attribute("class") or ""
                if "disabled" in classes:
                    print("✓ PASS: Nút Tiếp tục bị mờ/disabled")
                    return
                nut.nth(i).click(force=True)
                page.wait_for_timeout(2000)
                if "chon-ghe" in page.url:
                    print("✓ PASS: Vẫn ở trang chọn ghế")
                    return
                else:
                    pytest.fail("🔥 BUG: Cho phép đi tiếp khi chưa chọn ghế nào!")
        pytest.skip("Không tìm thấy nút Tiếp tục")

    @allure.title("TC_06: Kiểm tra chức năng hủy chọn ghế")
    @allure.severity(allure.severity_level.NORMAL)
    def test_06_bo_chon_ghe(self, setup_page):
        page = setup_page
        print("\n[TC_06] Chọn 1 ghế rồi click lại để bỏ chọn")
        self._vao_trang_ghe_sach(page)
        
        ghe_trong = _tim_ghe_trong(page)
        if not ghe_trong:
            pytest.skip("Không có ghế trống")
        
        seat_text = ghe_trong[0].inner_text().strip()
        
        # Click chọn
        ghe_trong[0].click(force=True)
        page.wait_for_timeout(1000)
        
        # Click lại để bỏ chọn
        seat = page.locator(f".seat-cell:has-text('{seat_text}')").first
        seat.click(force=True)
        page.wait_for_timeout(1000)
        
        # Kiểm tra ghế đã trở lại trạng thái trống
        classes = seat.get_attribute("class")
        assert "seat-select" not in classes and "seat-process" not in classes, \
            "Ghế không trở lại trạng thái trống sau khi bỏ chọn"
        print("✓ PASS: Ghế đã trở lại trạng thái trống sau khi bỏ chọn")

    @allure.title("TC_07: Kiểm tra ràng buộc không cho phép bỏ trống ghế giữa")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_07_bo_trong_ghe_giua(self, setup_page):
        page = setup_page
        print("\n[TC_07] Chọn 2 ghế bỏ trống ghế giữa -> Kiểm tra popup cảnh báo")
        self._vao_trang_ghe_sach(page)
        
        # Tìm 3 ghế liên tiếp trên cùng hàng
        ghe_lien_tiep = _tim_ghe_lien_tiep(page, 3)
        if not ghe_lien_tiep:
            pytest.skip("Không tìm được 3 ghế liên tiếp trên cùng hàng")
        
        # Chọn ghế 1 và ghế 3, bỏ trống DUY NHẤT ghế 2 ở giữa (1 ghế lẻ)
        ten_ghe_1 = ghe_lien_tiep[0].inner_text().strip()
        ten_ghe_2 = ghe_lien_tiep[1].inner_text().strip()
        ten_ghe_3 = ghe_lien_tiep[2].inner_text().strip()
        
        print(f"  -> Chọn ghế [{ten_ghe_1}] và [{ten_ghe_3}], BỎ TRỐNG 1 ghế [{ten_ghe_2}] ở giữa")
        print(f"  -> Ghế {ten_ghe_2} sẽ bị kẹt giữa 2 người lạ, không ai muốn ngồi!")
        ghe_lien_tiep[0].click(force=True)
        page.wait_for_timeout(500)
        ghe_lien_tiep[2].click(force=True)
        page.wait_for_timeout(1000)
        
        # Kiểm tra popup/alert cảnh báo bỏ trống ghế giữa
        alert_msg = _xu_ly_alert(page)
        if alert_msg:
            print(f"✓ PASS: Alert cảnh báo: '{alert_msg}'")
            _bo_chon_tat_ca_ghe(page)
            return
            
        # Thử bấm Tiếp tục xem có bị chặn không
        if _click_tiep_tuc_neu_co(page):
            page.wait_for_timeout(2000)
            
            # Kiểm tra alert mặc định
            alert_msg = _xu_ly_alert(page)
            if alert_msg:
                print(f"✓ PASS: Hệ thống chặn lại bằng Alert: '{alert_msg}'")
                _bo_chon_tat_ca_ghe(page)
                return
                
            # Kiểm tra modal popup tùy chỉnh của BetaCinema
            warning = page.locator(".modal.show, .sweet-alert, .toast, .bootbox, div[role='alert'], .modal-dialog")
            if warning.count() > 0 and warning.first.is_visible():
                warning_text = warning.first.inner_text().strip()
                # Có thể ấn nút OK/Đóng popup
                btn_ok = warning.first.locator("button:has-text('OK'), button:has-text('Đóng'), .bootbox-accept, button.close")
                if btn_ok.count() > 0:
                    btn_ok.first.click(force=True)
                
                print(f"✓ PASS: Hệ thống báo lỗi chặn bỏ trống ghế: '{warning_text}'")
                _bo_chon_tat_ca_ghe(page)
                return
                
            # Nếu vẫn qua được trang thanh toán
            if "thanh-toan" in page.url or "dich-vu" in page.url:
                pytest.fail(f"🔥 BUG TÌM THẤY: Chọn ghế {ten_ghe_1} và {ten_ghe_3}, bỏ trống ghế {ten_ghe_2} mà vẫn lọt qua bước thanh toán!")
            else:
                print("✓ PASS: Hệ thống không cho qua trang thanh toán (Nút Tiếp tục bị chặn ngầm).")
        else:
            print("✓ PASS: Nút Tiếp tục bị vô hiệu hóa khi để trống ghế giữa.")
    @allure.title("TC_08: Kiểm tra hiển thị bộ đếm thời gian giữ ghế")
    @allure.severity(allure.severity_level.NORMAL)
    def test_08_kiem_tra_thoi_gian(self, setup_page):
        page = setup_page
        print("\n[TC_08] Kiểm tra bộ đếm thời gian giữ vé xuất hiện")
        self._vao_trang_ghe_sach(page)
        
        # Chọn 1 ghế để panel thông tin hiện ra
        ghe_trong = _tim_ghe_trong(page)
        if ghe_trong:
            ghe_trong[0].click(force=True)
            page.wait_for_timeout(2000)
        
        # Tìm đồng hồ bằng nhiều cách
        timer = page.locator("div.time-to-left.value")
        if timer.count() > 0 and timer.first.is_visible():
            print(f"✓ PASS: Tìm thấy bộ đếm thời gian: {timer.first.inner_text().strip()}")
            _bo_chon_tat_ca_ghe(page)
            return
        
        # Thử tìm bằng text
        timer2 = page.locator("text=/\\d+:\\d+/")
        if timer2.count() > 0:
            for i in range(timer2.count()):
                txt = timer2.nth(i).inner_text().strip()
                if ":" in txt and len(txt) <= 5:
                    print(f"✓ PASS: Tìm thấy bộ đếm thời gian: {txt}")
                    _bo_chon_tat_ca_ghe(page)
                    return
        
        _bo_chon_tat_ca_ghe(page)
        pytest.fail("Không tìm thấy bộ đếm thời gian giữ vé trên giao diện!")

    @allure.title("TC_09: Kiểm tra bảo mật - can thiệp bộ đếm thời gian qua Client-side")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_09_bug_treo_session(self, setup_page):
        page = setup_page
        print("\n[TC_09] SĂN LỖI: Dùng JS đóng băng đồng hồ đếm ngược")
        self._vao_trang_ghe_sach(page)
            
        ghe_trong = _tim_ghe_trong(page)
        if not ghe_trong:
            pytest.skip("Không có ghế trống")
            
        ghe_trong[0].click(force=True)
        page.wait_for_timeout(2000)
        
        # Bước 1: Đọc giá trị đồng hồ TRƯỚC khi hack
        timer = page.locator("div.time-to-left.value")
        if timer.count() == 0 or not timer.first.is_visible():
            timer = page.locator("text=/\\d+:\\d+/")
            if timer.count() == 0:
                pytest.skip("Không tìm thấy đồng hồ đếm ngược")
        
        gia_tri_truoc = timer.first.inner_text().strip()
        print(f"  -> Đồng hồ TRƯỚC khi hack: [{gia_tri_truoc}]")
        
        # Bước 2: Tiêm JS phá hủy tất cả setInterval trên trang
        print("  -> Tiêm JavaScript: clearInterval() để đóng băng đồng hồ...")
        page.evaluate("""
            () => {
                // Xóa tất cả interval đang chạy (bao gồm cả countdown)
                for (let i = 1; i < 99999; i++) { clearInterval(i); }
            }
        """)
        
        # Bước 3: Đợi 5 giây, đồng hồ bình thường phải giảm đi ít nhất 5 giây
        print("  -> Đợi 5 giây xem đồng hồ có còn chạy không...")
        page.wait_for_timeout(5000)
        
        # Bước 4: Đọc lại giá trị đồng hồ SAU khi hack
        gia_tri_sau = timer.first.inner_text().strip()
        print(f"  -> Đồng hồ SAU 5 giây: [{gia_tri_sau}]")
        
        # Bước 5: So sánh
        if gia_tri_truoc == gia_tri_sau:
            pytest.fail(
                f"🔥 BUG TÌM THẤY: Đồng hồ bị ĐÓNG BĂNG thành công!\n"
                f"   Trước hack: {gia_tri_truoc}\n"
                f"   Sau 5 giây: {gia_tri_sau} (KHÔNG thay đổi!)\n"
                f"   → Kẻ gian có thể dùng JS giữ ghế VĨNH VIỄN mà không thanh toán!"
            )
        else:
            print(f"  ✓ PASS: Đồng hồ vẫn chạy bình thường ({gia_tri_truoc} → {gia_tri_sau})")
            _bo_chon_tat_ca_ghe(page)

    @allure.title("TC_10: Kiểm tra bảo mật - can thiệp giá vé ghế VIP qua Client-side")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_10_bug_hack_gia_ghe(self, setup_page):
        page = setup_page
        print("\n[TC_10] SĂN LỖI: Dùng DOM đổi giá vé xuống còn 1đ")
        self._vao_trang_ghe_sach(page)
            
        ghe_trong = _tim_ghe_trong(page)
        if not ghe_trong:
            pytest.skip("Không có ghế trống")
            
        gia_goc = ghe_trong[0].get_attribute("data-seat-price") or "0"
        print(f"  -> Giá gốc của ghế: {gia_goc} VND")
        
        print("  -> Bơm mã độc đổi giá ghế thành 1 VND...")
        ghe_trong[0].evaluate("node => { node.setAttribute('data-seat-price', '1'); node.setAttribute('data-price', '1'); }")
        
        ghe_trong[0].click(force=True)
        page.wait_for_timeout(2000)
        
        if _click_tiep_tuc_neu_co(page):
            from utils import _lay_tong_tien
            tong_tien = _lay_tong_tien(page)
            print(f"  -> Tổng tiền hệ thống tính toán: {tong_tien}")
            page.go_back()
            page.wait_for_timeout(2000)
            _bo_chon_tat_ca_ghe(page)
            
            if "1" in tong_tien and gia_goc not in tong_tien.replace(".","").replace(",",""):
                pytest.fail("🔥 BUG TÌM THẤY: Hệ thống nhận giá 1đ từ Frontend mà không kiểm tra lại ở Backend!")
            else:
                print("✓ PASS: Backend từ chối giá 1đ ảo, tính tiền chuẩn!")
        else:
            pytest.skip("Không bấm tiếp tục được")
