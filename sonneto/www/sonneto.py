import frappe
from frappe.sessions import get_csrf_token
from sonneto.seo import lap_context

no_cache = 1
sitemap = 0


def get_context(context):
    context.no_cache = 1
    try:
        context.update(lap_context(frappe.local.request.path))
    except frappe.DoesNotExistError:
        # Tránh xử lý lỗi tài liệu chung của Frappe đổi lỗi này sang 403.
        raise frappe.PageDoesNotExistError("Không tìm thấy trang.") from None
    context.csrf_token = get_csrf_token()
    return context
