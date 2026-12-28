"""Giữ canonical theo URL sau bước hậu xử lý template của Frappe 15/16."""
from frappe.website.page_renderers.template_page import TemplatePage


class TrangSonneto(TemplatePage):
    def can_render(self):
        return self.path == "sonneto" and super().can_render()

    def set_missing_values(self):
        canonical = self.context.get("canonical")
        super().set_missing_values()
        if canonical:
            self.context.canonical = canonical
