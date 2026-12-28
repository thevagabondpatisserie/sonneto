"""Kiểm dữ liệu khi lưu bằng Desk, API hay migrate."""
import json
import re
from urllib.parse import urlsplit
import frappe
from sonneto.noi_dung import hoc_phi, phieu_thu, video_nhung


def kiem_khoa(doc, method=None):
    try:
        phi = hoc_phi(doc.get("course_price"))
        phieu = phieu_thu(doc.get("sonneto_phieu_thu"))
    except ValueError as e:
        frappe.throw(str(e))
    if phi:
        if doc.get("currency") not in (None, "", "VND"):
            frappe.throw("Học phí Sonneto dùng đồng Việt Nam (VND).")
        doc.currency = "VND"
        doc.paid_course = 1
        doc.disable_self_learning = 1
    doc.sonneto_phieu_thu = json.dumps(phieu, ensure_ascii=False) if phieu else None


def kiem_bai(doc, method=None):
    try:
        doc.sonneto_video = video_nhung(doc.get("sonneto_video"))
    except ValueError as e:
        frappe.throw(str(e))


def kiem_cai_dat(doc):
    if not re.fullmatch(r"[A-Z0-9]{1,10}", doc.tien_to or ""):
        frappe.throw("Tiền tố chuyển khoản cần 1 đến 10 chữ in hoa không dấu hoặc số.")
    if doc.bin_ngan_hang and not re.fullmatch(r"[0-9]{6}", doc.bin_ngan_hang):
        frappe.throw("Mã BIN ngân hàng phải có 6 chữ số.")
    if doc.so_tai_khoan and not re.fullmatch(r"[A-Za-z0-9]{1,19}", doc.so_tai_khoan):
        frappe.throw("Số tài khoản cần từ 1 đến 19 chữ hoặc số.")
    if doc.ten_mien:
        try:
            u = urlsplit(doc.ten_mien)
            valid = u.scheme == "https" and u.hostname and not u.username and not u.password and not u.query and not u.fragment and u.path in ("", "/") and u.port in (None, 443)
        except ValueError:
            valid = False
        if not valid:
            frappe.throw("Tên miền chính phải là đường https, không có đường dẫn con.")
        doc.ten_mien = doc.ten_mien.rstrip("/")
    if doc.lap_chi_muc and not doc.ten_mien:
        frappe.throw("Điền tên miền chính trước khi bật lập chỉ mục.")


def kiem_ghi_chu(doc):
    if len(doc.noi_dung or "") > 20000:
        frappe.throw("Ghi chú tối đa 20.000 ký tự.")
    if frappe.db.get_value("Course Lesson", doc.bai, "course") != doc.khoa:
        frappe.throw("Bài học không thuộc khoá này.")


def kiem_bai_viet(doc):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", doc.slug or ""):
        frappe.throw("Slug chỉ dùng chữ thường không dấu, số và dấu gạch nối.")
    from frappe.utils.html_utils import sanitize_html
    doc.noi_dung = sanitize_html(doc.noi_dung or "", always_sanitize=True)
