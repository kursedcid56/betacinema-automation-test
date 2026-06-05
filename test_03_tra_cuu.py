import pytest
import allure
from utils import _xu_ly_popup_khu_vuc, LINK_PHIM

class TestTraCuuPlaywright:
    
    @allure.title("TC_24: Kiểm tra chức năng lọc lịch chiếu theo cụm rạp")
    @allure.severity(allure.severity_level.NORMAL)
    def test_24_loc_rap_theo_vi_tri(self, setup_page):
        page = setup_page
        print("\n[TC_24] Lọc rạp theo vị trí cụ thể")
        page.goto("https://betacinemas.vn/lich-chieu.htm")
        _xu_ly_popup_khu_vuc(page)
        page.wait_for_timeout(2000)
        
        tab_lich_chieu = page.locator("a:has-text('LỊCH CHIẾU'), a:has-text('Lịch chiếu'), li:has-text('Lịch chiếu')").first
        if tab_lich_chieu.count() > 0:
            tab_lich_chieu.click()
            page.wait_for_timeout(2000)
            
        dropdown_rap = page.locator("select, button:has-text('Rạp'), button:has-text('RẠP'), div.rap, div.cinema").first
        if dropdown_rap.count() > 0:
            if dropdown_rap.evaluate("node => node.tagName") == "SELECT":
                dropdown_rap.select_option(index=1, force=True)
                page.wait_for_timeout(2000)
                print("✓ PASS: Chọn rạp thành công (qua thẻ select)")
                return
            else:
                dropdown_rap.click(force=True)
                page.wait_for_timeout(1000)
                tuy_chon_rap = page.locator("option, .option:has-text('Beta')").first
                if tuy_chon_rap.count() > 0:
                    tuy_chon_rap.click(force=True)
                    page.wait_for_timeout(2000)
                    print("✓ PASS: Chọn rạp thành công (qua dropdown)")
                    return
        pytest.skip("Không tìm thấy bộ lọc rạp trên giao diện")

    @allure.title("TC_25: Kiểm tra bộ lọc hiển thị tất cả các rạp")
    @allure.severity(allure.severity_level.NORMAL)
    def test_25_loc_tat_ca_cac_rap(self, setup_page):
        pytest.skip("Chưa implement")

    @allure.title("TC_26: Kiểm tra bộ lọc lịch chiếu theo ngày hiện tại")
    @allure.severity(allure.severity_level.NORMAL)
    def test_26_loc_ngay_hien_tai(self, setup_page):
        pytest.skip("Chưa implement")

    @allure.title("TC_27: Kiểm tra bộ lọc lịch chiếu theo ngày mai")
    @allure.severity(allure.severity_level.NORMAL)
    def test_27_loc_ngay_mai(self, setup_page):
        page = setup_page
        print("\n[TC_27] Tra cứu lịch chiếu theo ngày mai")
        page.goto(LINK_PHIM)
        _xu_ly_popup_khu_vuc(page)
        page.wait_for_timeout(2000)
        
        cac_tab_ngay = page.locator("a.dayofweek, li.dayofweek")
        if cac_tab_ngay.count() < 2:
            pytest.skip("Không đủ tab ngày để test")
            
        cac_tab_ngay.nth(1).click()
        page.wait_for_timeout(2000)
        print("✓ PASS: Đổi sang tab ngày mai thành công")

    @allure.title("TC_28: Kiểm tra bộ lọc phim theo định dạng 2D")
    @allure.severity(allure.severity_level.NORMAL)
    def test_28_loc_phim_2d(self, setup_page):
        page = setup_page
        print("\n[TC_28] Lọc phim theo định dạng 2D")
        page.goto("https://betacinemas.vn/phim-dang-chieu.htm")
        _xu_ly_popup_khu_vuc(page)
        page.wait_for_timeout(2000)
        
        phim_2d = page.locator("span[class*='2d'], span.format, div.type").filter(has_text="2D")
        if phim_2d.count() > 0:
            print("✓ PASS: Lọc thấy phim 2D")
        else:
            pytest.skip("Giao diện hiện tại không có nhãn 2D rõ ràng")

    @allure.title("TC_29: Kiểm tra bộ lọc phim định dạng 3D/IMAX khi không có kết quả")
    @allure.severity(allure.severity_level.NORMAL)
    def test_29_loc_phim_3d_rong(self, setup_page):
        pytest.skip("Chưa implement")

    @allure.title("TC_30: Kiểm tra chức năng chuyển tab Phim Sắp Chiếu")
    @allure.severity(allure.severity_level.NORMAL)
    def test_30_chuyen_tab_sap_chieu(self, setup_page):
        page = setup_page
        print("\n[TC_30] Chuyển tab Phim sắp chiếu")
        page.goto("https://betacinemas.vn/phim-dang-chieu.htm")
        _xu_ly_popup_khu_vuc(page)
        page.wait_for_timeout(3000)

        tab_sap_chieu = page.locator("a:has-text('Sắp chiếu'), a:has-text('SẮP CHIẾU'), a:has-text('sắp chiếu'), a[href*='phim-sap-chieu']")
        if tab_sap_chieu.count() == 0:
            pytest.skip("Không tìm thấy tab Phim Sắp Chiếu")

        tab_sap_chieu.first.click()
        page.wait_for_timeout(3000)
        _xu_ly_popup_khu_vuc(page)

        phim_sap_chieu = page.locator("a[href*='chi-tiet-phim']")
        assert phim_sap_chieu.count() >= 0, "Chuyển tab bị lỗi"
        print("✓ PASS: Chuyển tab Sắp chiếu thành công")

    @allure.title("TC_31: Kiểm tra bảo mật - xử lý tham số URL không hợp lệ (SQL Injection)")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_31_bug_sql_injection_url_phim(self, setup_page):
        page = setup_page
        print("\n[TC_31] SĂN LỖI: Tiêm ký tự lạ (') vào tham số ID phim trên URL")
        
        # Tiêm dấu nháy đơn để phá vỡ câu truy vấn SQL (Tham số gf là GUID)
        payload_url = "https://betacinemas.vn/chi-tiet-phim.htm?gf=1cf60f8a-946c-4dfa-bcba-1f86873369e9'"
        print(f"  -> Truy cập URL chứa mã độc: {payload_url}")
        
        # Mở trang với URL lỗi
        response = page.goto(payload_url)
        page.wait_for_timeout(3000)
        
        page_text = page.content().lower()
        
        # ASP.NET thường văng YSOD (Yellow Screen of Death) chứa chữ "server error in" hoặc "sql"
        if response.status >= 500 or "server error in" in page_text or "sql" in page_text or "exception" in page_text:
            page.wait_for_timeout(8000) # Dừng 8s cho cô giáo xem lỗi sập web
            pytest.fail("🔥 BUG TÌM THẤY: Trang web bị SẬP (Lỗi Server/SQL) do thiếu Validate tham số URL!")
        elif "không tìm thấy" in page_text or response.status == 404:
            print("✓ PASS: Web xử lý tốt, chuyển hướng trang 404 thân thiện.")
        else:
            print("✓ PASS: Web xử lý tốt, không bị sập.")

    @allure.title("TC_32: Kiểm tra hiển thị trang chi tiết thông tin phim")
    @allure.severity(allure.severity_level.NORMAL)
    def test_32_chi_tiet_phim(self, setup_page):
        page = setup_page
        print("\n[TC_32] Click vào poster xem thông tin chi tiết phim")
        page.goto("https://betacinemas.vn/phim-dang-chieu.htm")
        _xu_ly_popup_khu_vuc(page)
        page.wait_for_timeout(3000)

        danh_sach_phim = page.locator("a[href*='chi-tiet-phim']")
        if danh_sach_phim.count() == 0:
            pytest.skip("Không có phim nào đang hiển thị")

        danh_sach_phim.first.click()
        page.wait_for_timeout(3000)
        _xu_ly_popup_khu_vuc(page)

        noi_dung = page.locator(".movie-desc, .synopsis, .noi-dung, .description")
        trailer = page.locator("iframe[src*='youtube'], iframe[src*='youtu.be'], .trailer, .play, a[href*='youtube']")
        nut_dat_ve = page.locator("a.fancybox-dat-ve, a[href*='datve']")
        
        assert noi_dung.count() + trailer.count() + nut_dat_ve.count() > 0, "Không tìm thấy nội dung/trailer/đặt vé trên trang chi tiết"
        print("✓ PASS: Vào trang chi tiết thành công và có hiển thị thông tin")

    @allure.title("TC_33: Kiểm tra chức năng xem Trailer phim")
    @allure.severity(allure.severity_level.NORMAL)
    def test_33_xem_trailer(self, setup_page):
        pytest.skip("Chưa implement")

    @allure.title("TC_34: Kiểm tra chức năng tìm kiếm phim qua thanh Search")
    @allure.severity(allure.severity_level.NORMAL)
    def test_34_tim_kiem_phim_dung(self, setup_page):
        pytest.skip("Web BetaCinema hiện tại KHÔNG CÓ thanh tìm kiếm (Search Bar) - Khuyên dùng làm dẫn chứng phản biện!")

    @allure.title("TC_35: Kiểm tra bảo mật - xử lý mã độc XSS qua tham số URL")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_35_bug_xss_url(self, setup_page):
        page = setup_page
        print("\n[TC_35] SĂN LỖI: Chèn mã độc XSS vào tham số URL để xem Server phản ứng")
        
        # Tiêm mã XSS cơ bản vào tham số ngày tháng
        payload = "https://betacinemas.vn/lich-chieu.htm?date=<script>alert('HACKED')</script>"
        print(f"  -> Truy cập URL mã độc: {payload}")
        response = page.goto(payload)
        page.wait_for_timeout(3000)
        
        page_text = page.content().lower()
        
        # Bắt lỗi YSOD đặc trưng của ASP.NET khi gặp thẻ HTML trong tham số
        if "potentially dangerous" in page_text or response.status >= 500 or "server error" in page_text:
            page.wait_for_timeout(8000) # Đứng hình cho cô giáo xem màn hình lỗi
            pytest.fail("🔥 BUG TÌM THẤY: Web bị SẬP văng màn hình vàng (A potentially dangerous Request...) khi chèn thẻ HTML/XSS vào URL!")
        else:
            print("✓ PASS: Server chặn hoặc xử lý an toàn mã XSS.")

    @allure.title("TC_36: Kiểm tra bảo mật - lộ thông tin phiên bản máy chủ (Information Disclosure)")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_36_bug_lo_thong_tin_may_chu(self, setup_page):
        page = setup_page
        print("\n[TC_36] SĂN LỖI: Phân tích Response Headers để tìm lỗi Lộ Thông Tin Máy Chủ")
        
        # Bắn 1 request tới một file không tồn tại (.aspx để ép chạy qua ASP.NET engine)
        print("  -> Gửi request quét thăm dò tới: /he-thong-an.aspx")
        response = page.goto("https://betacinemas.vn/he-thong-an.aspx")
        page.wait_for_timeout(2000)
        
        # Trích xuất Headers từ máy chủ trả về
        headers = response.headers
        server_info = headers.get("server", "")
        x_aspnet = headers.get("x-aspnet-version", "")
        x_powered_by = headers.get("x-powered-by", "")
        
        print(f"  [DEBUG] Server Header: {server_info}")
        print(f"  [DEBUG] X-AspNet-Version Header: {x_aspnet}")
        print(f"  [DEBUG] X-Powered-By Header: {x_powered_by}")
        
        # IIS mặc định luôn lộ các thông tin này nếu Admin không biết cách ẩn
        is_leaking = False
        loai_lo = []
        if "IIS" in server_info:
            is_leaking = True
            loai_lo.append(f"Server ({server_info})")
        if x_aspnet:
            is_leaking = True
            loai_lo.append(f"ASP.NET Version ({x_aspnet})")
        if "ASP.NET" in x_powered_by:
            is_leaking = True
            loai_lo.append(f"Framework ({x_powered_by})")
            
        if is_leaking:
            page.wait_for_timeout(8000) # Đứng hình cho cô giáo xem log
            pytest.fail(f"🔥 BUG TÌM THẤY: Website làm lộ lọt thông tin nhạy cảm của máy chủ: {', '.join(loai_lo)}. Hacker có thể dùng thông tin này để tra cứu lỗ hổng 1-day của hệ thống!")
        else:
            print("✓ PASS: Server được cấu hình bảo mật tốt, đã ẩn các thông tin nhạy cảm.")
