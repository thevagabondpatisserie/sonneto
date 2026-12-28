"""Adapter cho các RPC LMS đọc trực tiếp, bỏ qua quyền DocType."""
from importlib import import_module
import frappe
from sonneto.quyen import can_hoc, soan_khoa, duoc_doc_tep


def _module_bai():
    try:
        return import_module("lms.lms.lessons.page")
    except ModuleNotFoundError as e:
        if e.name not in {"lms.lms.lessons", "lms.lms.lessons.page"}:
            raise
        return import_module("lms.lms.utils")


def _tim_bai(course, chapter, lesson):
    ch = frappe.db.get_value("Chapter Reference", {"parent": course, "parenttype": "LMS Course", "idx": chapter}, "chapter")
    name = frappe.db.get_value("Lesson Reference", {"parent": ch, "parenttype": "Course Chapter", "idx": lesson}, "lesson") if ch else None
    if not name:
        frappe.throw("Không tìm thấy bài học.", frappe.DoesNotExistError)
    return name


@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def get_lesson(course, chapter, lesson, student_view=None):
    can_hoc(course, _tim_bai(course, chapter, lesson))
    module = _module_bai()
    args = dict(course=course, chapter=chapter, lesson=lesson)
    if module.__name__.endswith(".page"):
        args["student_view"] = student_view
    result = module.get_lesson(**args)
    if not soan_khoa(course) and isinstance(result, dict):
        for key in ("instructor_notes", "instructor_content", "sonneto_cong_thuc", "sonneto_cac_buoc", "sonneto_video"):
            result.pop(key, None)
    return result


@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def get_lesson_creation_details(course, chapter, lesson):
    if not soan_khoa(course):
        frappe.throw("Chỉ người soạn khoá được xem dữ liệu soạn bài.", frappe.PermissionError)
    return _module_bai().get_lesson_creation_details(course, chapter, lesson)


@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def get_course_outline(course, progress=False):
    # LMS 2.44 trả cả body/content từ outline công khai. Dùng allowlist metadata.
    from sonneto.api import _khoa, _danh_sach_bai
    _khoa(course, cong_khai=not soan_khoa(course))
    if soan_khoa(course):
        module = import_module("lms.lms.doctype.course_chapter.course_chapter")
        native = getattr(module, "get_course_outline", None)
        if native is None:
            native = import_module("lms.lms.utils").get_course_outline
        return native(course, progress)
    result = []
    refs = frappe.get_all("Chapter Reference", filters={"parent": course, "parenttype": "LMS Course"}, fields=["chapter", "idx"], order_by="idx")
    for ref, ch in zip(refs, _danh_sach_bai(course, frappe.session.user)):
        result.append({"name": ref.chapter, "chapter": ref.chapter, "title": ch["phan"], "idx": ref.idx, "lessons": [
            {"name": b["ma"], "title": b["ten"], "number": f"{ref.idx}-{n}", "is_complete": b["xong"]}
            for n, b in enumerate(ch["bai"], 1)]})
    return result


@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def serve_resource(file_url):
    if not duoc_doc_tep(file_url):
        frappe.throw("Chưa ghi danh hoặc khoá học đã hết hạn.", frappe.PermissionError)
    module = import_module("lms.lms.doctype.course_lesson.course_lesson")
    if hasattr(module, "serve_resource"):
        return module.serve_resource(file_url)
    from frappe.utils.response import download_private_file
    return download_private_file(file_url)
