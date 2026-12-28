"""Đơn chuyển khoản và quyền học trong một giao dịch của request Frappe."""
import secrets
from functools import wraps
from contextlib import contextmanager
import frappe
from frappe.utils import now_datetime, today
from sonneto import han_hoc
from sonneto.noi_dung import hoc_phi
from sonneto.quyen import dang_nhap, ghi_danh, quan_ly
from sonneto.vietqr import tao_chuoi, ve_svg

CHO = "Chờ thanh toán"
DA_TRA = "Đã thanh toán"
HUY = "Đã huỷ"


@contextmanager
def thao_tac(loai):
    cu = getattr(frappe.local, "sonneto_thao_tac_don", None)
    frappe.local.sonneto_thao_tac_don = loai
    try:
        yield
    finally:
        frappe.local.sonneto_thao_tac_don = cu


def cai_dat():
    return frappe.get_single("Sonneto Cai Dat")


def du_tai_khoan(cd=None):
    cd = cd or cai_dat()
    return bool(all(cd.get(k) for k in ("ten_ngan_hang", "bin_ngan_hang", "so_tai_khoan", "chu_tai_khoan")))


def khoa_dong_khoa(khoa):
    if not frappe.db.get_value("LMS Course", khoa, "name", for_update=True):
        frappe.throw("Không tìm thấy khoá học.", frappe.DoesNotExistError)


def don_cua_toi(ma, khoa_dong=False):
    dang_nhap()
    if khoa_dong:
        frappe.db.get_value("Sonneto Don Hang", ma, "name", for_update=True)
    d = frappe.get_doc("Sonneto Don Hang", ma, for_update=khoa_dong)
    if d.hoc_vien != frappe.session.user:
        frappe.throw("Không có quyền xem đơn hàng này.", frappe.PermissionError)
    return d


def thu_lai_khi_tranh_chap(fn):
    """Hai yêu cầu ghi cùng dòng: MariaDB 11 báo lỗi 1020 cho yêu cầu đến sau.

    Bỏ giao dịch dở, đọc lại dữ liệu mới rồi chạy lại từ đầu. Chỉ dùng cho hàm
    không có tác dụng phụ ngoài cơ sở dữ liệu.
    """
    @wraps(fn)
    def chay(*args, **kwargs):
        for lan in range(3):
            try:
                return fn(*args, **kwargs)
            except frappe.QueryDeadlockError:
                frappe.db.rollback()
                if lan == 2:
                    raise
    return chay


@frappe.whitelist(allow_guest=True, methods=["POST"])
@thu_lai_khi_tranh_chap
def tao_don(khoa):
    dang_nhap()
    khoa_dong_khoa(khoa)
    c = frappe.get_doc("LMS Course", khoa, for_update=True)
    if not c.published:
        frappe.throw("Khoá học chưa mở bán.")
    gd = ghi_danh(khoa, khoa_dong=True)
    if gd and han_hoc.con_hoc_duoc(gd.sonneto_het_han, today()):
        frappe.throw("Khoá học vẫn còn hạn. Anh chị có thể tiếp tục học.")
    cu = frappe.db.get_value("Sonneto Don Hang", {"hoc_vien": frappe.session.user, "khoa": khoa, "trang_thai": CHO}, "name", for_update=True)
    if cu:
        return {"maDon": cu}
    try:
        phi = hoc_phi(c.course_price)
    except ValueError as e:
        frappe.throw(str(e))
    if phi and c.currency != "VND":
        frappe.throw("Học phí cần được cấu hình bằng đồng Việt Nam (VND).")
    cd = cai_dat()
    if not phi or not du_tai_khoan(cd):
        frappe.throw("Khoá học chưa mở bán. Để lại số để Sonneto báo khi mở lớp.")
    # Ngắn để khách gõ tay được, bỏ ký tự dễ nhầm (0 O 1 I). Trùng thì khoá duy nhất chặn.
    ma_ck = (cd.tien_to or "SNT") + "".join(secrets.choice("23456789ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(8))
    d = frappe.get_doc({"doctype": "Sonneto Don Hang", "hoc_vien": frappe.session.user, "khoa": khoa,
                        "loai": "Gia hạn" if gd else "Mua mới", "so_tien": phi,
                        "noi_dung_ck": ma_ck, "trang_thai": CHO})
    with thao_tac("tao"):
        d.insert(ignore_permissions=True)
    return {"maDon": d.name}


@frappe.whitelist(allow_guest=True, methods=["GET"])
def don_hang(ma):
    d = don_cua_toi(ma)
    cd = cai_dat()
    qr = None
    if d.trang_thai == CHO and du_tai_khoan(cd):
        qr = ve_svg(tao_chuoi(cd.bin_ngan_hang, cd.so_tai_khoan, d.so_tien, d.noi_dung_ck))
    return {"maDon": d.name, "khoa": d.khoa, "tenKhoa": frappe.db.get_value("LMS Course", d.khoa, "title"),
            "loai": d.loai, "soTien": int(d.so_tien), "trangThai": d.trang_thai,
            "nganHang": {"ten": cd.ten_ngan_hang, "soTaiKhoan": cd.so_tai_khoan, "chuTaiKhoan": cd.chu_tai_khoan},
            "noiDungCk": d.noi_dung_ck, "qr": qr, "hoTro": cd.zalo or None}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@thu_lai_khi_tranh_chap
def huy_don(ma):
    d = don_cua_toi(ma, khoa_dong=True)
    if d.trang_thai != CHO:
        frappe.throw("Chỉ huỷ được đơn đang chờ thanh toán.")
    d.trang_thai = HUY
    with thao_tac("huy"):
        d.save(ignore_permissions=True)
    return "ok"


@frappe.whitelist(allow_guest=True, methods=["POST"])
@thu_lai_khi_tranh_chap
def xac_nhan_don(ma):
    dang_nhap()
    if not quan_ly():
        frappe.throw("Chỉ người quản lý được xác nhận đã nhận đủ tiền.", frappe.PermissionError)
    # Cùng thứ tự khoá với tao_don: khoá học, đơn, ghi danh.
    khoa = frappe.db.get_value("Sonneto Don Hang", ma, "khoa")
    khoa_dong_khoa(khoa)
    frappe.db.get_value("Sonneto Don Hang", ma, "name", for_update=True)
    d = frappe.get_doc("Sonneto Don Hang", ma, for_update=True)
    d.check_permission("write")
    if d.trang_thai == DA_TRA:
        return "ok"
    if d.trang_thai != CHO:
        frappe.throw("Đơn đã huỷ, không thể xác nhận thanh toán.")
    gd = ghi_danh(d.khoa, d.hoc_vien, khoa_dong=True)
    so_ngay = frappe.db.get_value("LMS Course", d.khoa, "sonneto_so_ngay_hoc", for_update=True)
    if gd:
        # Kể cả người quản lý đã ghi danh tay sau khi khách tạo đơn.
        e = frappe.get_doc("LMS Enrollment", gd.name, for_update=True)
        e.sonneto_het_han = han_hoc.han_moi_khi_gia_han(gd.sonneto_het_han, today(), so_ngay)
        e.save(ignore_permissions=True)
        d.loai = "Gia hạn"
    else:
        frappe.get_doc({"doctype": "LMS Enrollment", "member": d.hoc_vien, "course": d.khoa,
                        "member_type": "Student", "sonneto_het_han": han_hoc.tinh_het_han(today(), so_ngay)}).insert(ignore_permissions=True)
    d.trang_thai, d.nguoi_xac_nhan, d.luc_xac_nhan = DA_TRA, frappe.session.user, now_datetime()
    with thao_tac("xac_nhan"):
        d.save(ignore_permissions=True)
    # Không commit tại đây: Frappe commit POST thành công, rollback khi có lỗi.
    return "ok"
