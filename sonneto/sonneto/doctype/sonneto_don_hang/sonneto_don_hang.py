import frappe
from frappe.model.document import Document
from sonneto.quyen import quan_ly
from sonneto.don_hang import CHO, DA_TRA, HUY


class SonnetoDonHang(Document):
    def validate(self):
        action = getattr(frappe.local, "sonneto_thao_tac_don", None)
        if self.is_new():
            if action != "tao" or self.trang_thai != CHO:
                frappe.throw("Tạo đơn qua trang hồ sơ lớp của Sonneto.")
            return
        old = self.get_doc_before_save() or frappe.get_doc(self.doctype, self.name)
        for key in ("hoc_vien", "khoa", "so_tien", "noi_dung_ck"):
            if self.get(key) != old.get(key):
                frappe.throw("Không được thay đổi thông tin đã chốt của đơn.")
        if self.loai != old.loai and action != "xac_nhan":
            frappe.throw("Loại đơn do máy chủ xác định.")
        if self.trang_thai != old.trang_thai:
            allowed = old.trang_thai == CHO and ((self.trang_thai == DA_TRA and action == "xac_nhan" and quan_ly()) or (self.trang_thai == HUY and action == "huy"))
            if not allowed:
                frappe.throw("Dùng nút Đã nhận đủ tiền để xác nhận đơn.")
        if action != "xac_nhan" and any(self.get(k) != old.get(k) for k in ("nguoi_xac_nhan", "luc_xac_nhan")):
            frappe.throw("Thông tin xác nhận do máy chủ ghi.")

    def on_trash(self):
        if self.trang_thai == DA_TRA:
            frappe.throw("Không được xoá đơn đã thanh toán.")
