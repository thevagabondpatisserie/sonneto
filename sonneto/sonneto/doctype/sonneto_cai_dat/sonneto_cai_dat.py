from frappe.model.document import Document


class SonnetoCaiDat(Document):
    def validate(self):
        from sonneto.kiem_du_lieu import kiem_cai_dat
        kiem_cai_dat(self)
