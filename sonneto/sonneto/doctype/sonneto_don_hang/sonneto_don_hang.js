frappe.ui.form.on('Sonneto Don Hang', {
  refresh(frm) {
    if (frm.is_new() || frm.doc.trang_thai !== 'Chờ thanh toán') return;
    if (!frappe.user.has_role(['System Manager', 'Moderator'])) return;
    frm.add_custom_button('Đã nhận đủ tiền', async () => {
      const [user, course] = await Promise.all([
        frappe.db.get_value('User', frm.doc.hoc_vien, 'full_name'),
        frappe.db.get_value('LMS Course', frm.doc.khoa, 'title'),
      ]);
      const e = frappe.utils.escape_html;
      const text = `Xác nhận đã nhận đủ tiền của học viên <b>${e(user.message.full_name || frm.doc.hoc_vien)}</b>, ` +
        `khoá <b>${e(course.message.title || frm.doc.khoa)}</b>, ` +
        `số tiền <b>${Number(frm.doc.so_tien).toLocaleString('vi-VN')} đồng</b>? Quyền học sẽ được cấp ngay.`;
      frappe.confirm(text, () => frappe.call({
        method: 'sonneto.api.xac_nhan_don', args: { ma: frm.doc.name }, freeze: true,
        freeze_message: 'Đang xác nhận và cấp quyền học', callback: () => frm.reload_doc(),
      }));
    });
  },
});
