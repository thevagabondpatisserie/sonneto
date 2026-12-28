app_name = "sonneto"
app_title = "Sonneto"
app_publisher = "Công ty TNHH Patisserie Vagabond"
app_description = "Web Sonneto: trang giới thiệu, khoá học có hạn học, R&D cho quán"
app_email = "thevagabondbakery@gmail.com"
app_license = "unlicensed"

required_apps = ["lms"]

# Không bắt đường chung, giữ nguyên /login, /lms, /app.
home_page = "sonneto"
website_route_rules = [
    {"from_route": route, "to_route": "sonneto"}
    for route in ("/", "/lop/<slug>", "/so-tay", "/so-tay/<slug>", "/cho-quan",
                  "/dat-mua/<ma_don>", "/khoa-cua-toi", "/hoc/<khoa>/<bai>")
]

after_install = ["sonneto.cai_dat.after_migrate"]
after_migrate = ["sonneto.cai_dat.after_migrate"]

doc_events = {
    "LMS Enrollment": {
        "before_insert": ["sonneto.quyen.bao_ve_ghi_danh", "sonneto.su_kien.dat_han_khi_ghi_danh"],
        "validate": "sonneto.quyen.bao_ve_ghi_danh",
    },
    "LMS Course": {"before_validate": "sonneto.kiem_du_lieu.kiem_khoa"},
    "Course Lesson": {"validate": "sonneto.kiem_du_lieu.kiem_bai"},
    "File": {"validate": "sonneto.quyen.kiem_tep"},
}
has_permission = {"*": "sonneto.quyen.quyen_tai_lieu"}
permission_query_conditions = {"Course Lesson": "sonneto.quyen.dieu_kien_bai"}
for _doctype in ("Sonneto Don Hang", "Sonneto Ghi Chu", "Sonneto Cau Hoi", "Sonneto Cai Dat", "Sonneto Bai Viet"):
    permission_query_conditions[_doctype] = "sonneto.quyen.dieu_kien_rieng"
override_doctype_class = {"LMS Course": "sonneto.tuong_thich.SonnetoCourse", "LMS Enrollment": "sonneto.tuong_thich.SonnetoEnrollment", "File": "sonneto.tuong_thich.SonnetoFile"}
override_whitelisted_methods = {
    "lms.lms.utils.get_lesson": "sonneto.bao_ve_lms.get_lesson",
    "lms.lms.lessons.page.get_lesson": "sonneto.bao_ve_lms.get_lesson",
    "lms.lms.utils.get_lesson_creation_details": "sonneto.bao_ve_lms.get_lesson_creation_details",
    "lms.lms.lessons.page.get_lesson_creation_details": "sonneto.bao_ve_lms.get_lesson_creation_details",
    "lms.lms.doctype.course_chapter.course_chapter.get_course_outline": "sonneto.bao_ve_lms.get_course_outline",
    "lms.lms.utils.get_course_outline": "sonneto.bao_ve_lms.get_course_outline",
    "lms.lms.doctype.course_lesson.course_lesson.serve_resource": "sonneto.bao_ve_lms.serve_resource",
}
scheduler_events = {"daily": ["sonneto.su_kien.nhac_sap_het_han"]}

after_request = ["sonneto.seo.sau_request"]
page_renderer = ["sonneto.trang.TrangSonneto"]
