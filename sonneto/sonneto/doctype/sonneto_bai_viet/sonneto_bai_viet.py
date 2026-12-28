from frappe.model.document import Document


class SonnetoBaiViet(Document):
    def validate(self):
        from sonneto.kiem_du_lieu import kiem_bai_viet
        kiem_bai_viet(self)
