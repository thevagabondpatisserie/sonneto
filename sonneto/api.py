"""Hợp đồng API Sonneto. GET để đọc, POST có CSRF để ghi."""
import json

import frappe
from frappe.rate_limiter import rate_limit
from frappe.utils import today
from frappe.utils.html_utils import sanitize_html

from sonneto import han_hoc
from sonneto.noi_dung import MA_MAU, hoc_phi, phieu_thu, video_nhung
from sonneto.quyen import can_hoc, dang_nhap, ghi_danh
from sonneto.don_hang import (  # Các hàm giữ whitelist khi xuất qua sonneto.api.
    tao_don, don_hang, huy_don, xac_nhan_don, du_tai_khoan, thu_lai_khi_tranh_chap,
)


def _html(value):
    return sanitize_html(value or "", always_sanitize=True)


def _json(value, default):
    try:
        return json.loads(value) if value else default
    except (ValueError, TypeError):
        return default


def _khoa(ma, cong_khai=True):
    c = frappe.get_doc("LMS Course", ma)
    if cong_khai and not c.published:
        frappe.throw("Không tìm thấy khoá học.", frappe.DoesNotExistError)
    return c


def _the_khoa(c):
    try:
        phi = hoc_phi(c.get("course_price"))
    except ValueError as e:
        frappe.throw(str(e))
    return {"ma": c.name, "ten": c.title, "moTa": c.short_introduction or "", "anh": c.image or None,
            "anhMoTa": c.get("sonneto_anh_mo_ta") or c.title, "hinhThuc": c.get("sonneto_hinh_thuc") or "Online",
            "soBai": c.get("lessons") or 0, "thoiLuong": c.get("sonneto_thoi_luong"),
            "soNgayHoc": han_hoc.so_ngay_hoc(c.get("sonneto_so_ngay_hoc")),
            "mau": MA_MAU.get(c.get("sonneto_mau_bia")), "hocPhi": phi}


@frappe.whitelist(allow_guest=True, methods=["GET"])
def danh_sach_khoa():
    # Chỉ đọc khoá; không lấy công thức, phiếu cân hay nội dung bài học.
    return [_the_khoa(frappe.get_doc("LMS Course", name)) for name in
            frappe.get_all("LMS Course", filters={"published": 1}, pluck="name", order_by="featured desc, published_on desc")]


def _danh_sach_bai(khoa, user=None):
    xong = set(frappe.get_all("LMS Course Progress", filters={"member": user, "course": khoa, "status": "Complete"}, pluck="lesson")) if user and user != "Guest" else set()
    ds = []
    for ch in frappe.get_all("Chapter Reference", filters={"parent": khoa, "parenttype": "LMS Course"}, fields=["chapter"], order_by="idx"):
        bai = []
        for lr in frappe.get_all("Lesson Reference", filters={"parent": ch.chapter, "parenttype": "Course Chapter"}, fields=["lesson"], order_by="idx"):
            b = frappe.db.get_value("Course Lesson", {"name": lr.lesson, "course": khoa}, ["name", "title", "sonneto_thoi_luong"], as_dict=True)
            if b:
                bai.append({"ma": b.name, "ten": b.title, "thoiLuong": b.sonneto_thoi_luong or "", "xong": b.name in xong})
        ds.append({"phan": frappe.db.get_value("Course Chapter", ch.chapter, "title"), "bai": bai})
    return ds


def _bai_phang(khoa):
    return [b["ma"] for ch in _danh_sach_bai(khoa) for b in ch["bai"]]


def _bai_dau(khoa):
    ds = _bai_phang(khoa)
    return ds[0] if ds else None


@frappe.whitelist(allow_guest=True, methods=["GET"])
def chi_tiet_khoa(ma):
    c = _khoa(ma)
    out = _the_khoa(c)
    user = frappe.session.user
    gd = ghi_danh(ma) if user != "Guest" else None
    don = frappe.db.get_value("Sonneto Don Hang", {"hoc_vien": user, "khoa": ma, "trang_thai": "Chờ thanh toán"}, "name") if user != "Guest" else None
    trang_thai = "khach" if user == "Guest" else "chua_mua"
    if gd:
        trang_thai = "dang_hoc" if han_hoc.con_hoc_duoc(gd.sonneto_het_han, today()) else "het_han"
    if don and trang_thai != "dang_hoc":
        trang_thai = "cho_thanh_toan"
    gv = []
    for row in frappe.get_all("Course Instructor", filters={"parent": ma, "parenttype": "LMS Course"}, pluck="instructor", order_by="idx"):
        u = frappe.db.get_value("User", row, ["full_name", "user_image"], as_dict=True)
        if u:
            gv.append({"ten": u.full_name, "anh": u.user_image})
    out.update({"gioiThieu": _html(c.description), "lamDuoc": c.get("sonneto_lam_duoc") or "", "giangVien": gv,
                "chuong": [{"ten": ch["phan"], "bai": [{"ten": b["ten"], "thoiLuong": b["thoiLuong"]} for b in ch["bai"]]} for ch in _danh_sach_bai(ma)],
                "phieuThu": phieu_thu(c.get("sonneto_phieu_thu")), "trangThai": trang_thai, "maDon": don,
                "baiTiep": (gd.current_lesson or _bai_dau(ma)) if gd else None,
                "hetHan": str(gd.sonneto_het_han) if gd and gd.sonneto_het_han else None,
                "moBan": bool(out["hocPhi"] and du_tai_khoan())})
    return out


def _the_bai_viet(d):
    return {"slug": d.slug, "ten": d.ten, "tomTat": d.tom_tat, "anh": d.anh, "anhMoTa": d.anh_mo_ta,
            "chuyenMuc": d.chuyen_muc, "ngay": str(d.ngay) if d.ngay else None}


@frappe.whitelist(allow_guest=True, methods=["GET"])
def danh_sach_bai_viet():
    return [_the_bai_viet(frappe.get_doc("Sonneto Bai Viet", n)) for n in
            frappe.get_all("Sonneto Bai Viet", filters={"da_dang": 1}, pluck="name", order_by="ngay desc, creation desc")]


@frappe.whitelist(allow_guest=True, methods=["GET"])
def bai_viet(slug):
    name = frappe.db.get_value("Sonneto Bai Viet", {"slug": slug, "da_dang": 1}, "name")
    if not name:
        frappe.throw("Không tìm thấy bài viết.", frappe.DoesNotExistError)
    d = frappe.get_doc("Sonneto Bai Viet", name)
    k = frappe.db.get_value("LMS Course", {"name": d.khoa_lien_quan, "published": 1}, ["name", "title"], as_dict=True) if d.khoa_lien_quan else None
    return {**_the_bai_viet(d), "noiDung": _html(d.noi_dung), "khoaLienQuan": {"ma": k.name, "ten": k.title} if k else None}


@frappe.whitelist(allow_guest=True, methods=["GET"])
def khoa_cua_toi():
    dang_nhap()
    user = frappe.session.user
    ds = frappe.get_all("LMS Enrollment", filters={"member": user}, fields=["course", "current_lesson", "sonneto_het_han"], order_by="modified desc")
    return {"hocVien": {"ten": frappe.db.get_value("User", user, "first_name") or "", "homNay": today()},
            "khoaHoc": [_the_khoa(_khoa(g.course, cong_khai=False)) for g in ds],
            "ghiDanh": [{"khoa": g.course, "daHoc": _dem_xong(g.course),
                         "hetHan": str(g.sonneto_het_han) if g.sonneto_het_han else None,
                         "baiTiep": g.current_lesson or _bai_dau(g.course)} for g in ds],
            "donCho": [{"maDon": d.name, "khoa": d.khoa, "tenKhoa": frappe.db.get_value("LMS Course", d.khoa, "title"), "soTien": int(d.so_tien)} for d in
                       frappe.get_all("Sonneto Don Hang", filters={"hoc_vien": user, "trang_thai": "Chờ thanh toán"}, fields=["name", "khoa", "so_tien"], order_by="creation desc")]}


def _dem_xong(khoa):
    # Query builder tránh biểu thức count dạng chuỗi bị Frappe 16 từ chối.
    progress = frappe.qb.DocType("LMS Course Progress")
    query = frappe.qb.from_(progress).select(progress.lesson).where(
        (progress.member == frappe.session.user) & (progress.course == khoa) & (progress.status == "Complete"))
    if getattr(frappe.local, "request", None) and frappe.local.request.method == "POST":
        query = query.for_update()
    return len({row[0] for row in query.run()})


def _noi_dung_bai(b):
    # LMS lưu EditorJS JSON; chỉ dựng các khối văn bản. Video đi riêng qua allowlist.
    raw = b.get("content")
    data = _json(raw, None)
    if isinstance(data, dict) and isinstance(data.get("blocks"), list):
        parts = []
        for block in data["blocks"]:
            if not isinstance(block, dict) or not isinstance(block.get("data"), dict):
                continue
            d = block["data"]
            if block.get("type") == "paragraph":
                parts.append("<p>" + str(d.get("text", "")) + "</p>")
            elif block.get("type") == "header":
                parts.append("<h2>" + str(d.get("text", "")) + "</h2>")
            elif block.get("type") == "list":
                parts.append("<ul>" + "".join("<li>" + str(i.get("content", "") if isinstance(i, dict) else i) + "</li>" for i in d.get("items", [])) + "</ul>")
        return _html("".join(parts))
    if raw:
        return _html(raw)
    # Markdown cũ dùng bộ chuyển đổi có sẵn của Frappe.
    from frappe.utils import markdown
    return _html(markdown(b.get("body") or ""))


def _video_bai(b):
    if b.get("sonneto_video"):
        return {"loai": "nhung", "url": video_nhung(b.sonneto_video)}
    content = _json(b.get("content"), {})
    for block in content.get("blocks", []) if isinstance(content, dict) else []:
        if not isinstance(block, dict) or block.get("type") != "upload":
            continue
        data = block.get("data") or {}
        if not isinstance(data, dict):
            continue
        url = data.get("file_url")
        if str(data.get("file_type", "")).lower() not in {"mp4", "webm", "ogg", "mov"}:
            continue
        if isinstance(url, str) and url.startswith("/private/files/") and frappe.db.exists("File", {"file_url": url, "is_private": 1}):
            from sonneto.quyen import duoc_doc_tep
            if duoc_doc_tep(url):
                return {"loai": "tep", "url": url}
    return None


@frappe.whitelist(allow_guest=True, methods=["GET"])
def bai_hoc(khoa, bai):
    gd = can_hoc(khoa, bai)
    b = frappe.get_doc("Course Lesson", bai)
    c = _khoa(khoa, cong_khai=False)
    ds = _bai_phang(khoa)
    if bai not in ds:
        frappe.throw("Bài chưa nằm trong mục lục khoá học.", frappe.DoesNotExistError)
    i = ds.index(bai)
    note = frappe.db.get_value("Sonneto Ghi Chu", {"hoc_vien": frappe.session.user, "bai": bai}, ["noi_dung", "modified"], as_dict=True)
    return {"ma": bai, "khoa": khoa, "tenKhoa": c.title, "hetHan": str(gd.sonneto_het_han) if gd and gd.sonneto_het_han else None,
            "homNay": today(), "ten": b.title, "tongBai": len(ds), "thuTu": i + 1,
            "thoiLuong": b.get("sonneto_thoi_luong") or "", "anhVideo": b.get("sonneto_anh_video") or None,
            "congThuc": _json(b.get("sonneto_cong_thuc"), {"ten": "", "nguyenLieu": [], "choBaoNhieu": {}}),
            "cacBuoc": _json(b.get("sonneto_cac_buoc"), []), "danhSach": _danh_sach_bai(khoa, frappe.session.user),
            "video": _video_bai(b),
            "ghiChu": {"noiDung": note.noi_dung, "luuLuc": str(note.modified)} if note else None,
            "baiTruoc": ds[i - 1] if i else None, "baiSau": ds[i + 1] if i + 1 < len(ds) else None,
            "xong": bool(frappe.db.exists("LMS Course Progress", {"member": frappe.session.user, "lesson": bai, "status": "Complete"})),
            "noiDung": _noi_dung_bai(b)}


def _khoa_hoc_vien(khoa, bai):
    can_hoc(khoa, bai)
    # Khoá cùng học viên, kể cả người soạn chưa có ghi danh.
    frappe.db.get_value("User", frappe.session.user, "name", for_update=True)
    can_hoc(khoa, bai)


def _van_ban(value, max_len=20000, bat_buoc=False):
    if not isinstance(value, str) or len(value) > max_len or (bat_buoc and not value.strip()):
        frappe.throw(f"Nội dung cần là văn bản, tối đa {max_len:,} ký tự.")
    return value


@frappe.whitelist(allow_guest=True, methods=["POST"])
@thu_lai_khi_tranh_chap
def luu_ghi_chu(khoa, bai, noi_dung):
    _khoa_hoc_vien(khoa, bai)
    noi_dung = _van_ban(noi_dung)
    name = frappe.db.get_value("Sonneto Ghi Chu", {"hoc_vien": frappe.session.user, "bai": bai}, "name", for_update=True)
    doc = frappe.get_doc("Sonneto Ghi Chu", name, for_update=True) if name else frappe.new_doc("Sonneto Ghi Chu")
    doc.update({"hoc_vien": frappe.session.user, "khoa": khoa, "bai": bai, "noi_dung": noi_dung})
    doc.save(ignore_permissions=True)
    return {"luuLuc": str(doc.modified)}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@thu_lai_khi_tranh_chap
def danh_dau_xong(khoa, bai):
    _khoa_hoc_vien(khoa, bai)
    name = frappe.db.get_value("LMS Course Progress", {"member": frappe.session.user, "lesson": bai}, "name", for_update=True)
    if name:
        d = frappe.get_doc("LMS Course Progress", name, for_update=True)
        if d.status != "Complete":
            d.status = "Complete"
            d.save(ignore_permissions=True)
    else:
        frappe.get_doc({"doctype": "LMS Course Progress", "member": frappe.session.user, "course": khoa, "lesson": bai, "status": "Complete"}).insert(ignore_permissions=True)
    ds = _bai_phang(khoa)
    gd = ghi_danh(khoa)
    if gd:
        completed = _dem_xong(khoa)
        frappe.db.set_value("LMS Enrollment", gd.name, {"current_lesson": ds[min(ds.index(bai) + 1, len(ds) - 1)] if bai in ds else bai,
                                                         "progress": completed * 100 / len(ds) if ds else 0})
    return {"xong": True, "daHoc": _dem_xong(khoa), "soBai": len(ds)}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=3600)
def gui_cau_hoi(khoa, bai, noi_dung):
    can_hoc(khoa, bai)
    frappe.get_doc({"doctype": "Sonneto Cau Hoi", "hoc_vien": frappe.session.user, "khoa": khoa, "bai": bai,
                    "cau_hoi": _van_ban(noi_dung, bat_buoc=True)}).insert(ignore_permissions=True)
    return "ok"


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=5, seconds=3600)
def gui_yeu_cau(can=None, ten=None, sdt=None, loi_nhan=None, khoa=None):
    so = han_hoc.chuan_hoa_sdt(sdt)
    if not so:
        frappe.throw("Anh chị cho xin số điện thoại hoặc Zalo để Sonneto gọi lại.")
    if can not in ("khoa", "quan"):
        frappe.throw("Vui lòng chọn khoá học hoặc làm bánh cho quán.")
    if khoa:
        _khoa(khoa)
    frappe.get_doc({"doctype": "Yeu Cau Lien He", "quan_tam": "Làm bánh cho quán" if can == "quan" else "Khoá học",
                    "ten": (ten or "")[:140], "so_dien_thoai": so, "loi_nhan": (loi_nhan or "")[:2000], "khoa": khoa}).insert(ignore_permissions=True)
    return "ok"
