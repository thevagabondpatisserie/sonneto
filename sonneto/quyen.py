"""Một cửa kiểm quyền học; hook chỉ thu hẹp quyền của LMS."""
from urllib.parse import unquote

import frappe
from frappe.utils import today
from sonneto import han_hoc


def dang_nhap():
    if frappe.session.user == "Guest":
        frappe.throw("Cần đăng nhập để xem mục này.", frappe.PermissionError)


def quan_ly(user=None):
    user = user or frappe.session.user
    return user == "Administrator" or bool({"System Manager", "Moderator"} & set(frappe.get_roles(user)))


def soan_khoa(khoa, user=None):
    user = user or frappe.session.user
    return quan_ly(user) or bool(user != "Guest" and khoa and (
        frappe.db.get_value("LMS Course", khoa, "owner") == user
        or frappe.db.exists("Course Instructor", {"parenttype": "LMS Course", "parent": khoa, "instructor": user})
    ))


def ghi_danh(khoa, user=None, khoa_dong=False):
    return frappe.db.get_value("LMS Enrollment", {"course": khoa, "member": user or frappe.session.user},
                               ["name", "sonneto_het_han", "current_lesson"], as_dict=True, for_update=khoa_dong)


def duoc_hoc(khoa, user=None):
    user = user or frappe.session.user
    if soan_khoa(khoa, user):
        return True
    if user == "Guest" or not khoa:
        return False
    gd = ghi_danh(khoa, user)
    return bool(gd and han_hoc.con_hoc_duoc(gd.sonneto_het_han, today()))


def can_hoc(khoa, bai=None):
    dang_nhap()
    if bai and frappe.db.get_value("Course Lesson", bai, "course") != khoa:
        frappe.throw("Bài học không thuộc khoá này.", frappe.PermissionError)
    if not duoc_hoc(khoa):
        frappe.throw("Chưa ghi danh hoặc khoá học đã hết hạn. Gia hạn để học tiếp.", frappe.PermissionError)
    return ghi_danh(khoa)


def _cho_hook():
    # v15: hook cuối trả khác None thắng; v16: mọi hook phải không từ chối.
    return None if int(frappe.__version__.split(".")[0]) < 16 else True


def quyen_bai(doc, ptype=None, user=None, **kwargs):
    if soan_khoa(doc.get("course"), user):
        return _cho_hook()
    if ptype not in (None, "read", "select") or not duoc_hoc(doc.get("course"), user):
        return False
    return _cho_hook()


def dieu_kien_bai(user=None, **kwargs):
    user = user or frappe.session.user
    if quan_ly(user):
        return ""
    if user == "Guest":
        return "1=0"
    u, ngay = frappe.db.escape(user), frappe.db.escape(today())
    return f"""(`tabCourse Lesson`.course IN (
        SELECT name FROM `tabLMS Course` WHERE owner={u}
        UNION SELECT parent FROM `tabCourse Instructor` WHERE instructor={u} AND parenttype='LMS Course'
        UNION SELECT course FROM `tabLMS Enrollment` WHERE member={u}
          AND (sonneto_het_han IS NULL OR sonneto_het_han >= {ngay})
    ))"""


def quyen_rieng(doc, ptype=None, user=None, **kwargs):
    # Học viên chỉ đi qua API Sonneto, kể cả với dữ liệu của chính họ.
    return _cho_hook() if quan_ly(user) else False


def dieu_kien_rieng(user=None, **kwargs):
    return "" if quan_ly(user) else "1=0"


def tham_chieu_tep(file_url):
    """Tệp đính trực tiếp hoặc nhúng trong nội dung LMS cũ và mới."""
    from frappe.query_builder.functions import Locate
    file_url = unquote(file_url or "")
    if not file_url.startswith("/private/files/"):
        return []
    refs = [(r.attached_to_name, r.attached_to_field in {"instructor_notes", "instructor_content"})
            for r in frappe.get_all("File", filters={"file_url": file_url, "attached_to_doctype": "Course Lesson"},
                                    fields=["attached_to_name", "attached_to_field"]) if r.attached_to_name]
    lesson = frappe.qb.DocType("Course Lesson")
    for field in ("body", "content", "instructor_notes", "instructor_content"):
        if frappe.get_meta("Course Lesson").has_field(field):
            rows = frappe.qb.from_(lesson).select(lesson.name).where(Locate(file_url, lesson[field]) > 0).run()
            refs.extend((r[0], field.startswith("instructor_")) for r in rows)
    return list(set(refs))


def duoc_doc_tep(file_url, user=None):
    refs = tham_chieu_tep(file_url)
    for bai, instructor_only in refs:
        course = frappe.db.get_value("Course Lesson", bai, "course")
        if not duoc_hoc(course, user) or (instructor_only and not soan_khoa(course, user)):
            return False
    return True


def quyen_tep(doc, ptype=None, user=None, **kwargs):
    if not duoc_doc_tep(doc.get("file_url"), user):
        return False
    return _cho_hook()


def bao_ve_ghi_danh(doc, method=None):
    if soan_khoa(doc.course):
        return
    if doc.is_new():
        dang_nhap()
        # Mọi quyền học do Sonneto cấp: qua đơn đã xác nhận hoặc quản lý ghi danh tay.
        # Khoá đã đăng mà chưa điền học phí không được thành khoá miễn phí.
        frappe.throw("Khoá này cần được Sonneto xác nhận trước khi ghi danh.", frappe.PermissionError)
    else:
        cu = doc.get_doc_before_save() or frappe.get_doc("LMS Enrollment", doc.name)
        for key in ("member", "course", "sonneto_het_han", "member_type", "enrollment_from_batch"):
            if str(doc.get(key) or "") != str(cu.get(key) or ""):
                frappe.throw("Chỉ người quản lý được sửa quyền và hạn học.", frappe.PermissionError)


def kiem_tep(doc, method=None):
    if doc.get("attached_to_doctype") == "Course Lesson" and not doc.get("is_private"):
        frappe.throw("Tệp đính vào bài học phải là tệp riêng tư.")


def quyen_tai_lieu(doc, ptype=None, user=None, **kwargs):
    # Hook '*' cuối cùng để v15 không để hook trả True của LMS bỏ qua veto.
    if doc.doctype == "Course Lesson":
        return quyen_bai(doc, ptype, user)
    if doc.doctype == "File":
        return quyen_tep(doc, ptype, user)
    if doc.doctype in {"Sonneto Don Hang", "Sonneto Ghi Chu", "Sonneto Cau Hoi", "Sonneto Cai Dat", "Sonneto Bai Viet"}:
        return quyen_rieng(doc, ptype, user)
    return _cho_hook()
