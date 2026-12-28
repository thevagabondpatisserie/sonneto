"""Metadata và nội dung HTML công khai, không lấy dữ liệu bài học trả phí."""
from html import escape
from urllib.parse import quote

import frappe
from markupsafe import Markup
from frappe.utils import get_url, strip_html
from sonneto.noi_dung import json_an_toan


def _chu(value):
    return strip_html(str(value or ""))


def _lien_ket(path, title):
    return '<a href="' + escape(path, quote=True) + '">' + escape(title or "") + '</a>'


def ten_mien():
    return (frappe.get_single("Sonneto Cai Dat").ten_mien or get_url()).rstrip("/")


def duong_dan_cong_khai():
    result = ["/", "/so-tay", "/cho-quan"]
    result += ["/lop/" + quote(n, safe="") for n in frappe.get_all("LMS Course", filters={"published": 1}, pluck="name")]
    result += ["/so-tay/" + quote(n, safe="") for n in frappe.get_all("Sonneto Bai Viet", filters={"da_dang": 1}, pluck="slug")]
    return result


def lap_context(path):
    from sonneto.api import danh_sach_khoa, chi_tiet_khoa, danh_sach_bai_viet, bai_viet
    cd = frappe.get_single("Sonneto Cai Dat")
    base = ten_mien()
    path = "/" + path.strip("/")
    if path == "/sonneto":
        path = "/"
    parts = path.strip("/").split("/")
    private = parts[0] in {"dat-mua", "khoa-cua-toi", "hoc"}
    title, desc, img = "Tủ lớp học Sonneto", "Học làm bánh cùng Sonneto Pâtisserie Lab.", None
    body = ""
    nodes = [{"@type": "Organization", "@id": base + "/#sonneto", "name": "Sonneto", "url": base + "/"}]
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Sonneto", "item": base + "/"}]
    if path == "/":
        courses = danh_sach_khoa()
        body = "<ul>" + "".join("<li>" + _lien_ket("/lop/" + quote(k["ma"], safe=""), k["ten"]) + "</li>" for k in courses) + "</ul>"
        if not courses:
            body += "<p>Lớp mới đang chuẩn bị. " + _lien_ket("/cho-quan", "Để lại số để Sonneto liên hệ") + "</p>"
        body += _lien_ket("/so-tay", "Sổ tay trong bếp") + " · " + _lien_ket("/cho-quan", "Làm bánh cho quán")
    elif len(parts) == 2 and parts[0] == "lop":
        k = chi_tiet_khoa(parts[1])
        title, desc, img = k["ten"], _chu(k["moTa"]), k["anh"]
        body = k["gioiThieu"]
        body += "<h2>Danh sách bài học</h2>" + "".join("<h3>" + escape(ch["ten"] or "") + "</h3><ul>" + "".join("<li>" + escape(b["ten"]) + "</li>" for b in ch["bai"]) + "</ul>" for ch in k["chuong"])
        body += _lien_ket("/", "Về tủ lớp")
        nodes.append({"@type": "Course", "name": _chu(title), "description": desc, "url": base + path,
                      "provider": {"@id": base + "/#sonneto"}})
    elif path == "/so-tay":
        title, desc = "Sổ tay trong bếp", "Những ghi chép làm bánh tại Sonneto."
        body = "<ul>" + "".join("<li>" + _lien_ket("/so-tay/" + quote(b["slug"], safe=""), b["ten"]) + "<p>" + escape(b["tomTat"] or "") + "</p></li>" for b in danh_sach_bai_viet()) + "</ul>"
    elif len(parts) == 2 and parts[0] == "so-tay":
        b = bai_viet(parts[1])
        title, desc, img, body = b["ten"], _chu(b["tomTat"]), b["anh"], b["noiDung"]
        body += _lien_ket("/so-tay", "Về sổ tay")
        article = {"@type": "Article", "headline": _chu(title), "description": desc, "url": base + path, "publisher": {"@id": base + "/#sonneto"}}
        if b["ngay"]:
            article["datePublished"] = b["ngay"]
        if img:
            article["image"] = get_url(img) if img.startswith("/") else img
        nodes.append(article)
    elif path == "/cho-quan":
        title, desc = "Làm bánh cho quán", "Cùng Sonneto xây thực đơn bánh phù hợp với quán."
        body = "<ol><li>Chia sẻ nhu cầu và điều kiện bếp.</li><li>Cùng thử bánh và điều chỉnh công thức.</li><li>Hướng dẫn thực hiện tại quán.</li></ol>"
    elif path == "/khoa-cua-toi":
        title, desc = "Khoá của tôi", "Đăng nhập để mở tủ lớp của bạn."
    elif len(parts) == 2 and parts[0] == "dat-mua":
        # Chỉ trả khung trang; dữ liệu đơn do API kiểm quyền rồi mới trả.
        if not frappe.db.exists("Sonneto Don Hang", parts[1]):
            frappe.throw("Không tìm thấy đơn hàng.", frappe.DoesNotExistError)
        title, desc = "Phiếu thanh toán", "Đăng nhập để xem phiếu thanh toán của bạn."
    elif len(parts) == 3 and parts[0] == "hoc":
        if not frappe.db.exists("LMS Course", {"name": parts[1], "published": 1}) or not frappe.db.exists("Course Lesson", {"name": parts[2], "course": parts[1]}):
            frappe.throw("Không tìm thấy bài học.", frappe.DoesNotExistError)
        title, desc = "Bàn học Sonneto", "Đăng nhập để tiếp tục học."
    else:
        frappe.throw("Không tìm thấy trang.", frappe.DoesNotExistError)
    title, desc = _chu(title), _chu(desc)[:300]
    if path != "/":
        crumbs.append({"@type": "ListItem", "position": 2, "name": title, "item": base + path})
    nodes.append({"@type": "BreadcrumbList", "itemListElement": crumbs})
    return {"tieu_de": Markup(escape(title + " | Sonneto")), "mo_ta": Markup(escape(desc, quote=True)), "canonical": Markup(escape(base + quote(path, safe="/-%"), quote=True)),
            "robots": "index,follow" if cd.lap_chi_muc and not private else "noindex,nofollow",
            "og_anh": Markup(escape(((base + img) if img and img.startswith("/") else img) or "", quote=True)),
            "json_ld": json_an_toan({"@context": "https://schema.org", "@graph": nodes}) if not private else "{}",
            "noi_dung_tinh": "<section><h1>" + escape(title) + "</h1><p>" + escape(desc) + "</p>" + body + "</section>"}


def sau_request(response, request=None):
    # Cả trang do LMS/Frappe dựng cũng phải tôn trọng công tắc lập chỉ mục.
    path = (request.path if request else "").rstrip("/") or "/"
    public = path in {"/", "/so-tay", "/cho-quan"} or path.startswith(("/lop/", "/so-tay/"))
    if not frappe.db.get_single_value("Sonneto Cai Dat", "lap_chi_muc") or not public or response.status_code >= 400:
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
