"""Giữ controller LMS/File, chỉ thêm cửa kiểm quyền của Sonneto."""
import frappe
from frappe.core.doctype.file.file import File
from lms.lms.doctype.lms_enrollment.lms_enrollment import LMSEnrollment
from sonneto.quyen import duoc_doc_tep, tham_chieu_tep, quan_ly, bao_ve_ghi_danh


class SonnetoEnrollment(LMSEnrollment):
    def validate_course_enrollment_eligibility(self):
        # LMS 2.44 kiểm tên cột thanh toán không còn tồn tại trong chính schema
        # 2.44. Chỉ quản lý ghi danh tay/xác nhận đơn được bỏ kiểm cổng LMS.
        if quan_ly():
            return
        bao_ve_ghi_danh(self)
        return super().validate_course_enrollment_eligibility()


class SonnetoFile(File):
    def is_downloadable(self):
        if not duoc_doc_tep(self.file_url):
            return False
        if tham_chieu_tep(self.file_url):
            # LMS Student không có read DocPerm Course Lesson ở 2.4x.
            # Cửa can_hoc ở trên đã xác nhận ghi danh/hạn hoặc người soạn.
            return True
        return super().is_downloadable()


from lms.lms.doctype.lms_course.lms_course import LMSCourse


class SonnetoCourse(LMSCourse):
    def validate_payments_app(self):
        # Sonneto xác nhận chuyển khoản, không dùng cổng Payments của LMS 2.4x.
        # Giữ toàn bộ validate còn lại của LMS, bao gồm số tiền và tiền tệ.
        return
