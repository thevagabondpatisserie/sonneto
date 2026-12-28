from frappe.model.document import Document


class SonnetoGhiChu(Document):
    def validate(self):
        from sonneto.kiem_du_lieu import kiem_ghi_chu
        kiem_ghi_chu(self)
