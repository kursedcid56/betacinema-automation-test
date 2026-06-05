LINK_PHIM = "https://betacinemas.vn/chi-tiet-phim.htm?gf=1cf60f8a-946c-4dfa-bcba-1f86873369e9"

def _xu_ly_popup_khu_vuc(page):
    try:
        modal = page.locator("div#modal-location")
        if modal.count() > 0 and modal.is_visible():
            btn = modal.locator("button, a").filter(has_text="Đồng ý").first
            if btn.is_visible():
                btn.click()
                page.wait_for_timeout(1000)
    except:
        pass

def vao_so_do_ghe(page, showtime_index=0):
    page.goto(LINK_PHIM, wait_until="domcontentloaded")
    page.wait_for_timeout(2000)

    # Xử lý popup quảng cáo/địa điểm nếu có
    _xu_ly_popup_khu_vuc(page)
    
    # Đợi cho lịch chiếu load xong (BetaCinema thường load qua Ajax)
    page.wait_for_timeout(3000)
    
    nut_booking = page.locator("a[onclick*='bookingSeat'], a[onclick*='ChooseCinema'], .showtime-item")
    if nut_booking.count() == 0:
        print("  [DEBUG] Không tìm thấy suất chiếu nào cho phim này. Đang thử phim khác...")
        page.goto("https://betacinemas.vn/chi-tiet-phim.htm?gf=9d073dc0-9e63-4700-aa4d-04bca9f1d07c", wait_until="domcontentloaded") # Phim khác
        page.wait_for_timeout(3000)
        nut_booking = page.locator("a[onclick*='bookingSeat'], a[onclick*='ChooseCinema'], .showtime-item")
        
    if nut_booking.count() == 0:
        print("  [DEBUG] Thất bại: Không có suất chiếu nào mở bán trên web lúc này.")
        return False
        
    for i in range(nut_booking.count()):
        if nut_booking.nth(i).is_visible():
            nut_booking.nth(i).click()
            page.wait_for_timeout(2000)
            
            # Xử lý popup xác nhận (nút ĐỒNG Ý hoặc TIẾP TỤC)
            tiep_tuc = page.locator("a:has-text('TIẾP TỤC'), button:has-text('TIẾP TỤC'), a.btn-continue, button.btn-continue, a:has-text('ĐỒNG Ý'), button:has-text('ĐỒNG Ý')")
            if tiep_tuc.count() > 0 and tiep_tuc.first.is_visible():
                tiep_tuc.first.click()
                
            # Đợi sơ đồ ghế load xong
            try:
                page.wait_for_selector(".seat-cell", state="visible", timeout=10000)
                page.wait_for_timeout(2000) # Đợi thêm 1 chút cho animation (nếu có)
            except:
                print("  [DEBUG] Không load được sơ đồ ghế sau khi bấm suất chiếu.")
                pass
                
            return True
        
    return False

def _tim_ghe_trong(page):
    # Lấy các ghế bình thường, vip, đôi chưa có người mua, loại bỏ lối đi, ghế hỏng, ghế ẩn và ghế đã chọn
    ghes = page.locator(".seat-cell:not(.seat-sold):not(.seat-booked):not(.seat-process):not(.seat-hold):not(.seat-pending):not(.seat-for-way):not(.seat-hidden):not(.seat-broken):not(.seat-double-hidden):not(.seat-select)")
    result = []
    for i in range(ghes.count()):
        if ghes.nth(i).is_visible():
            result.append(ghes.nth(i))
    print(f"DEBUG: Found {len(result)} available seats.")
    return result

def _click_tiep_tuc_neu_co(page):
    nut_tiep_tuc = page.locator("a:has-text('TIẾP TỤC'), button:has-text('TIẾP TỤC')")
    for i in range(nut_tiep_tuc.count()):
        if nut_tiep_tuc.nth(i).is_visible():
            nut_tiep_tuc.nth(i).click()
            page.wait_for_timeout(2000)
            return True
    return False

def _xu_ly_alert(page):
    msg = getattr(page, 'last_alert_msg', None)
    page.last_alert_msg = None  # Reset after reading
    return msg

def _chon_ghe_va_tiep_tuc(page):
    ghe_trong = _tim_ghe_trong(page)
    if not ghe_trong:
        return False
        
    ghe_trong[0].click()
    page.wait_for_timeout(1000)
    
    nut_tiep_tuc = page.locator("a:has-text('TIẾP TỤC'), button:has-text('TIẾP TỤC')")
    for i in range(nut_tiep_tuc.count()):
        if nut_tiep_tuc.nth(i).is_visible():
            nut_tiep_tuc.nth(i).click()
            page.wait_for_timeout(3000)
            
            # Kiểm tra đã sang trang combo/dịch vụ/thanh toán
            url = page.url
            has_combo_ui = page.locator(".btn-plus").count() > 0 or page.locator(".combo-quantity").count() > 0
            if "dat-ve" in url or "thanh-toan" in url or "dich-vu" in url or has_combo_ui:
                return True
    return False

def _lay_tong_tien(page):
    import re
    # Tìm phần tử chứa tổng tiền (hỗ trợ cả VNĐ, vnđ, đ, ₫)
    selectors = [
        ".total-price", ".amount", ".price", 
        "[class*='total']", "[class*='price']", "[class*='amount']"
    ]
    for sel in selectors:
        els = page.locator(sel)
        for i in range(els.count()):
            if els.nth(i).is_visible():
                text = els.nth(i).inner_text().lower()
                if "vnđ" in text or "vnd" in text or "₫" in text or "đ" in text:
                    # Trích xuất số từ chuỗi (ví dụ: "360.000 vnđ" -> "360000")
                    so = re.sub(r'[^\d]', '', text)
                    if so:
                        return so
    return "0"

def _bo_chon_tat_ca_ghe(page):
    """Bỏ chọn tất cả ghế đang được chọn (seat-select) để reset trạng thái sạch."""
    max_retries = 20
    retries = 0
    while retries < max_retries:
        selected = page.locator(".seat-select, .seat-process")
        if selected.count() == 0:
            break
        selected.first.click(force=True)
        page.wait_for_timeout(300)
        retries += 1
    print(f"  [CLEANUP] Đã bỏ chọn tất cả ghế (retry={retries})")

def _tim_ghe_lien_tiep(page, so_luong):
    """Tìm một dãy ghế trống liên tiếp trên cùng 1 hàng (cùng div.full-width)."""
    rows = page.locator("div.full-width")
    for r in range(rows.count()):
        row = rows.nth(r)
        # Lấy tất cả các ghế (cả ghế đã bán và ghế trống) trong hàng
        all_seats = row.locator(".seat-cell:not(.seat-hidden):not(.seat-double-hidden)")
        
        # Tìm 1 chuỗi N ghế trống liên tiếp
        lien_tiep = []
        for i in range(all_seats.count()):
            ghe = all_seats.nth(i)
            # Nếu ghế hiện tại là ghế trống (không có class seat-sold, seat-booked, etc)
            classes = ghe.get_attribute("class") or ""
            is_sold_or_locked = "seat-sold" in classes or "seat-booked" in classes or "seat-process" in classes or "seat-hold" in classes or "seat-pending" in classes or "seat-broken" in classes
            
            if ghe.is_visible() and not is_sold_or_locked:
                lien_tiep.append(ghe)
                if len(lien_tiep) == so_luong:
                    return lien_tiep
            else:
                # Gãy chuỗi liên tiếp, reset lại
                lien_tiep = []
                
    return None

