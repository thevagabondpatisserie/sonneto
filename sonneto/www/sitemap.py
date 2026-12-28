"""Frappe ưu tiên trang www của app cài sau; cùng cơ chế www/sitemap.xml gốc."""
import frappe
from sonneto.seo import duong_dan_cong_khai, ten_mien

no_cache = 1
sitemap = 0
base_template_path = "www/sitemap.xml"


def get_context(context):
    context.no_cache = 1
    context.links = []
    if frappe.get_single("Sonneto Cai Dat").lap_chi_muc:
        context.links = [{"loc": ten_mien() + path} for path in duong_dan_cong_khai()]
    return context
