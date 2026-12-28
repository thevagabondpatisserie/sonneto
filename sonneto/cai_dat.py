"""Chạy sau mỗi lần migrate: thêm các trường Sonneto vào doctype của Frappe Learning."""

import frappe

from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

TRUONG = {
    "LMS Course": [
        {"fieldname": "sonneto_section", "fieldtype": "Section Break", "label": "Sonneto", "insert_after": "category"},
        {"fieldname": "sonneto_so_ngay_hoc", "fieldtype": "Int", "label": "Số ngày được học", "default": "180",
         "description": "Tính từ ngày ghi danh. Để trống là 180 ngày (6 tháng).", "insert_after": "sonneto_section"},
        {"fieldname": "sonneto_hinh_thuc", "fieldtype": "Select", "label": "Hình thức", "options": "Online\nTại bếp",
         "default": "Online", "insert_after": "sonneto_so_ngay_hoc"},
        {"fieldname": "sonneto_thoi_luong", "fieldtype": "Data", "label": "Thời lượng (lớp tại bếp)",
         "description": "Ví dụ: 1 ngày. Khoá online để trống, web tự hiện số bài.", "insert_after": "sonneto_hinh_thuc"},
        {"fieldname": "sonneto_anh_mo_ta", "fieldtype": "Data", "label": "Mô tả ảnh",
         "description": "Người trong ảnh đang làm gì. Dùng cho người khiếm thị và Google.", "insert_after": "sonneto_thoi_luong"},
        {"fieldname": "sonneto_mau_bia", "fieldtype": "Select", "label": "Màu bìa hồ sơ",
         "options": "\nCacao\nDâu\nBơ\nPistachio\nMâm xôi\nKem",
         "description": "Màu tập hồ sơ của khoá ở trang chủ. Để trống thì web tự xoay vòng màu.",
         "insert_after": "sonneto_anh_mo_ta"},
        {"fieldname": "sonneto_lam_duoc", "fieldtype": "Small Text", "label": "Học xong làm được gì",
         "description": "Một hai câu, hiện trên tờ giấy đầu tiên khi khách mở hồ sơ khoá.",
         "insert_after": "sonneto_mau_bia"},
    ],
    "LMS Enrollment": [
        {"fieldname": "sonneto_het_han", "fieldtype": "Date", "label": "Học được tới ngày",
         "description": "Tự điền khi ghi danh. Sửa tay để gia hạn riêng cho một học viên.", "insert_after": "course"},
    ],
    "Course Lesson": [
        {"fieldname": "sonneto_section", "fieldtype": "Section Break", "label": "Sonneto", "insert_after": "assessments"},
        {"fieldname": "sonneto_thoi_luong", "fieldtype": "Data", "label": "Độ dài video", "description": "Ví dụ 22:10",
         "insert_after": "sonneto_section"},
        {"fieldname": "sonneto_anh_video", "fieldtype": "Attach Image", "label": "Ảnh bìa video", "insert_after": "sonneto_thoi_luong"},
        {"fieldname": "sonneto_cong_thuc", "fieldtype": "Code", "options": "JSON", "label": "Công thức (gram)",
         "insert_after": "sonneto_anh_video"},
        {"fieldname": "sonneto_cac_buoc", "fieldtype": "Code", "options": "JSON", "label": "Các bước gắn phút",
         "insert_after": "sonneto_cong_thuc"},
    ],
}


# Dữ liệu học chỉ lộ qua bai_hoc sau khi kiểm quyền.
for _field in TRUONG["Course Lesson"]:
    if _field["fieldname"] in {"sonneto_cong_thuc", "sonneto_cac_buoc"}:
        _field["permlevel"] = 1
TRUONG["Course Lesson"].append({"fieldname": "sonneto_video", "fieldtype": "Data", "label": "Video nhúng Sonneto", "permlevel": 1, "insert_after": "sonneto_cac_buoc"})
TRUONG["LMS Course"].append({"fieldname": "sonneto_phieu_thu", "fieldtype": "Code", "options": "JSON", "label": "Phiếu thử tay", "insert_after": "sonneto_lam_duoc"})


def after_migrate():
    from frappe.custom.doctype.property_setter.property_setter import make_property_setter
    from frappe.permissions import add_permission, update_permission_property
    from frappe.website.utils import clear_cache
    create_custom_fields(TRUONG, ignore_validate=True, update=True)
    for field in ("body", "content", "youtube", "instructor_notes", "instructor_content"):
        if frappe.get_meta("Course Lesson").has_field(field):
            make_property_setter("Course Lesson", field, "permlevel", 1, "Int")
    for role in ("System Manager", "Moderator", "Course Creator", "LMS Instructor"):
        if frappe.db.exists("Role", role):
            if not frappe.db.exists("Custom DocPerm", {"parent": "Course Lesson", "role": role, "permlevel": 1}):
                add_permission("Course Lesson", role, permlevel=1)
            for key in ("read", "write"):
                update_permission_property("Course Lesson", role, 1, key, 1)
    frappe.db.add_unique("Sonneto Ghi Chu", ["hoc_vien", "bai"], constraint_name="sonneto_ghi_chu_hoc_vien_bai")
    # Chỉ đồng bộ cờ bán với học phí, không tự tạo dữ liệu mẫu hay tài khoản.
    for c in frappe.get_all("LMS Course", filters={"course_price": [">", 0]}, fields=["name", "currency"]):
        if c.currency not in (None, "", "VND"):
            frappe.throw("Cần xác nhận học phí VND cho khoá trước khi migrate Sonneto: " + c.name)
        frappe.db.set_value("LMS Course", c.name, {"paid_course": 1, "disable_self_learning": 1, "currency": "VND"}, update_modified=False)
    kiem_thu_tu_hook()
    frappe.clear_cache(doctype="Course Lesson")
    clear_cache()


def kiem_thu_tu_hook():
    from sonneto import hooks
    # Frappe 15 dùng hook cuối có kết quả, không gộp veto như 16.
    if int(frappe.__version__.split(".")[0]) < 16:
        methods = frappe.get_hooks("has_permission").get("*", [])
        if not methods or methods[-1] != "sonneto.quyen.quyen_tai_lieu":
            frappe.throw("Sonneto phải đứng sau LMS trong thứ tự app để bảo vệ quyền học trên Frappe 15.")
    for method, replacement in hooks.override_whitelisted_methods.items():
        active = frappe.get_hooks("override_whitelisted_methods").get(method, [])
        if not active or active[-1] != replacement:
            frappe.throw("Hook đọc bài của Sonneto bị app khác ghi đè: " + method)
    for doctype, path in hooks.override_doctype_class.items():
        if frappe.get_hooks("override_doctype_class").get(doctype, [])[-1:] != [path]:
            frappe.throw("Controller bảo vệ Sonneto bị app khác ghi đè: " + doctype)
