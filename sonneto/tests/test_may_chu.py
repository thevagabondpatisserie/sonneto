"""Kiểm trên site Frappe thật: bench --site <test-site> run-tests --app sonneto.

Fixture có tiền tố ngẫu nhiên, chỉ chạy khi allow_tests. Các ca HTTP và tranh chấp
cần commit fixture để kết nối khác nhìn thấy; tearDownClass xoá đúng fixture.
Không chạy trên site sản xuất.
"""
import json
import re
import uuid
import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch
from urllib.parse import quote

import frappe
from frappe.utils import add_days, today
from sonneto import api, han_hoc
from sonneto.quyen import can_hoc


class TestMayChu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not frappe.conf.get("allow_tests"):
            raise unittest.SkipTest("Chỉ chạy trên site kiểm thử có allow_tests.")
        cls.site, cls.sites_path = frappe.local.site, frappe.local.sites_path
        cls.old_user = frappe.session.user
        frappe.set_user("Administrator")
        cls.prefix = "sonneto-test-" + uuid.uuid4().hex[:10]
        cls.users, cls.tokens = {}, {}
        cls.settings = frappe.get_single("Sonneto Cai Dat").as_dict()
        cd = frappe.get_single("Sonneto Cai Dat")
        cd.update({"ten_ngan_hang": "Ngân hàng kiểm thử", "bin_ngan_hang": "970436", "so_tai_khoan": "123456789",
                   "chu_tai_khoan": "KIEM THU", "tien_to": "SNT", "ten_mien": "https://sonneto.test", "lap_chi_muc": 0})
        cd.save()
        for key in ("a", "b", "c", "race", "notes", "mod"):
            name = f"{cls.prefix}-{key}@example.test"
            u = frappe.get_doc({"doctype": "User", "email": name, "first_name": key, "enabled": 1,
                               "user_type": "System User" if key == "mod" else "Website User", "send_welcome_email": 0})
            if frappe.db.exists("Role", "LMS Student"):
                u.append("roles", {"role": "LMS Student"})
            if key == "mod":
                u.append("roles", {"role": "Moderator"})
            u.insert(ignore_permissions=True)
            u.api_key, u.api_secret = uuid.uuid4().hex, uuid.uuid4().hex
            cls.tokens[key] = f"token {u.api_key}:{u.api_secret}"
            u.save(ignore_permissions=True)
            cls.users[key] = name
        cls.course = frappe.get_doc({"doctype": "LMS Course", "title": cls.prefix, "short_introduction": "Khoá để kiểm thử",
                                    "description": "<p>Giới thiệu công khai</p>", "published": 1,
                                    "course_price": 490000, "currency": "VND", "sonneto_so_ngay_hoc": 30,
                                    "instructors": [{"instructor": "Administrator"}]}).insert(ignore_permissions=True).name
        cls.chapter = frappe.get_doc({"doctype": "Course Chapter", "title": "Chương kiểm", "course": cls.course}).insert(ignore_permissions=True).name
        c = frappe.get_doc("LMS Course", cls.course)
        c.append("chapters", {"chapter": cls.chapter})
        c.save(ignore_permissions=True)
        cls.lesson = frappe.get_doc({"doctype": "Course Lesson", "title": "Bài kiểm", "course": cls.course, "chapter": cls.chapter,
                                    "body": "NỘI DUNG RIÊNG", "sonneto_cong_thuc": '{"ten":"CÔNG THỨC BÍ MẬT","nguyenLieu":[{"ten":"Bơ","gam":123}]}',
                                    "sonneto_video": "https://player.vimeo.com/video/123"}).insert(ignore_permissions=True).name
        ch = frappe.get_doc("Course Chapter", cls.chapter)
        ch.append("lessons", {"lesson": cls.lesson})
        ch.save(ignore_permissions=True)
        cls.enrollments = {}
        for key, days in (("a", -1), ("b", 20), ("notes", 20)):
            e = frappe.get_doc({"doctype": "LMS Enrollment", "course": cls.course, "member": cls.users[key],
                                "member_type": "Student", "sonneto_het_han": add_days(today(), days)}).insert(ignore_permissions=True)
            cls.enrollments[key] = e.name
        cls.file = frappe.get_doc({"doctype": "File", "file_name": cls.prefix + '.txt', "content": "TỆP RIÊNG SONNETO",
                                   "is_private": 1, "attached_to_doctype": "Course Lesson", "attached_to_name": cls.lesson}).insert(ignore_permissions=True)
        frappe.set_user(cls.users['b'])
        api.luu_ghi_chu(cls.course, cls.lesson, "Ghi chú của B")
        cls.note = frappe.db.get_value("Sonneto Ghi Chu", {"hoc_vien": cls.users['b'], "bai": cls.lesson}, "name")
        frappe.set_user(cls.users['c'])
        cls.order = api.tao_don(cls.course)['maDon']
        frappe.set_user("Administrator")
        frappe.db.commit()

    @classmethod
    def tearDownClass(cls):
        frappe.set_user("Administrator")
        frappe.db.rollback()
        # Dọn theo ID fixture, không xoá dữ liệu khác của site.
        for dt, filters in (
            ("Sonneto Don Hang", {"khoa": cls.course}), ("Sonneto Ghi Chu", {"khoa": cls.course}),
            ("Sonneto Cau Hoi", {"khoa": cls.course}), ("LMS Course Progress", {"course": cls.course}),
            ("LMS Enrollment", {"course": cls.course}), ("Lesson Reference", {"parent": cls.chapter}),
            ("Chapter Reference", {"parent": cls.course}), ("Course Instructor", {"parent": cls.course}),
        ):
            frappe.db.delete(dt, filters)
        frappe.delete_doc("File", cls.file.name, ignore_permissions=True, force=True)
        for dt, name in (("Course Lesson", cls.lesson), ("Course Chapter", cls.chapter), ("LMS Course", cls.course)):
            frappe.db.delete(dt, {"name": name})
        for user in cls.users.values():
            frappe.delete_doc("User", user, ignore_permissions=True, force=True)
        cd = frappe.get_single("Sonneto Cai Dat")
        cd.update({df.fieldname: cls.settings.get(df.fieldname) for df in cd.meta.fields})
        cd.save(ignore_permissions=True)
        frappe.db.commit()
        frappe.set_user(cls.old_user)

    def setUp(self):
        frappe.set_user("Administrator")

    def tearDown(self):
        frappe.db.rollback()
        frappe.set_user("Administrator")

    def http(self, path, user=None, method="GET", data=None):
        # WSGI chạy kết nối riêng giống request thật, auth bằng khoá của fixture.
        def run():
            from werkzeug.test import Client
            from werkzeug.wrappers import Response
            from frappe.app import application
            headers = {"Accept": "application/json"}
            if user:
                headers['Authorization'] = self.tokens[user]
            with patch("frappe.app.get_site_name", return_value=self.site):
                response = Client(application, Response).open(path, method=method, json=data, headers=headers)
                body, status = response.get_data(as_text=True), response.status_code
                response.close()
                return status, body
        with ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(run).result(timeout=30)

    def rpc(self, method, user=None, **params):
        from urllib.parse import urlencode
        return self.http('/api/method/' + method + '?' + urlencode(params), user)

    def test_khach_khong_co_cong_thuc(self):
        frappe.set_user("Guest")
        public = json.dumps(api.danh_sach_khoa(), ensure_ascii=False)
        self.assertNotIn('CÔNG THỨC BÍ MẬT', public)
        self.assertNotIn('hoSo', public)
        self.assertNotIn('phieuCan', public)
        detail = api.chi_tiet_khoa(self.course)
        self.assertEqual(detail['trangThai'], 'khach')
        self.assertNotIn('congThuc', detail)
        from sonneto.bao_ve_lms import get_course_outline
        self.assertNotIn('NỘI DUNG RIÊNG', json.dumps(get_course_outline(self.course), ensure_ascii=False))

    def test_khach_nhan_403_tieng_viet(self):
        calls = [('khoa_cua_toi', {}), ('don_hang', {'ma': self.order}), ('bai_hoc', {'khoa': self.course, 'bai': self.lesson})]
        for method, params in calls:
            status, body = self.rpc('sonneto.api.' + method, **params)
            self.assertEqual(status, 403, body)
            messages = json.loads(json.loads(body).get('_server_messages', '[]'))
            self.assertTrue(any('đăng nhập' in json.loads(m).get('message', '') for m in messages), body)

    def test_khach_cac_ham_ghi_deu_bi_chan(self):
        frappe.set_user('Guest')
        calls = [lambda: api.tao_don(self.course), lambda: api.huy_don(self.order), lambda: api.xac_nhan_don(self.order),
                 lambda: api.luu_ghi_chu(self.course, self.lesson, 'x'), lambda: api.danh_dau_xong(self.course, self.lesson),
                 lambda: api.gui_cau_hoi(self.course, self.lesson, 'x')]
        for call in calls:
            with self.assertRaisesRegex(frappe.PermissionError, 'đăng nhập'):
                call()

    def test_a_khong_doc_duoc_du_lieu_cua_b(self):
        frappe.set_user(self.users['a'])
        with self.assertRaises(frappe.PermissionError):
            api.don_hang(self.order)
        from frappe.client import get
        for dt, name in [('Sonneto Don Hang', self.order), ('Sonneto Ghi Chu', self.note)]:
            with self.assertRaises(frappe.PermissionError):
                get(dt, name)
            status, _ = self.http('/api/resource/' + quote(dt) + '/' + quote(name), 'a')
            self.assertEqual(status, 403)

    def test_chua_mua_va_het_han_moi_duong(self):
        from frappe.client import get, get_value, get_list
        from sonneto.bao_ve_lms import get_lesson, get_lesson_creation_details
        for user in ('a', 'c'):
            frappe.set_user(self.users[user])
            for action in (lambda: api.bai_hoc(self.course, self.lesson), lambda: get_lesson(self.course, 1, 1),
                           lambda: get_lesson_creation_details(self.course, 1, 1), lambda: get('Course Lesson', self.lesson)):
                with self.subTest(user=user), self.assertRaises(frappe.PermissionError):
                    action()
            for action in (lambda: get_value('Course Lesson', 'title', {'name': self.lesson}),
                           lambda: get_list('Course Lesson', fields=['name'], filters={'name': self.lesson})):
                try:
                    self.assertFalse(action())
                except frappe.PermissionError:
                    pass
            for path in ('/api/resource/Course%20Lesson/' + quote(self.lesson), '/api/resource/Course%20Lesson?fields=%5B%22name%22%5D',
                         self.file.file_url):
                status, body = self.http(path, user)
                self.assertNotEqual(status, 500, body)
                self.assertNotIn('NỘI DUNG RIÊNG', body)
                self.assertNotIn('TỆP RIÊNG SONNETO', body)
                if '?fields' not in path:
                    self.assertIn(status, (403, 404), body)
            for method, params in [
                ('lms.lms.utils.get_lesson', dict(course=self.course, chapter=1, lesson=1)),
                ('frappe.client.get', dict(doctype='Course Lesson', name=self.lesson)),
                ('frappe.client.get_value', dict(doctype='Course Lesson', fieldname='sonneto_cong_thuc', filters=json.dumps({'name': self.lesson}))),
                ('frappe.client.get_list', dict(doctype='Course Lesson', fields=json.dumps(['name', 'sonneto_cong_thuc']))),
            ]:
                status, body = self.rpc(method, user, **params)
                self.assertNotEqual(status, 500, body)
                self.assertNotIn('CÔNG THỨC BÍ MẬT', body)

    def test_nguoi_con_han_va_moderator(self):
        for user in ('b', 'mod'):
            frappe.set_user(self.users[user])
            result = api.bai_hoc(self.course, self.lesson)
            self.assertEqual(result['congThuc']['ten'], 'CÔNG THỨC BÍ MẬT')
        frappe.set_user(self.users['b'])
        self.assertEqual(api.bai_hoc(self.course, self.lesson)['ghiChu']['noiDung'], 'Ghi chú của B')

    def test_permlevel_chan_truong_nhay_cam(self):
        for field in ('sonneto_cong_thuc', 'sonneto_cac_buoc', 'sonneto_video', 'body', 'content'):
            self.assertEqual(frappe.get_meta('Course Lesson').get_field(field).permlevel, 1)
        status, body = self.rpc('frappe.client.get_value', 'b', doctype='Course Lesson', fieldname='sonneto_cong_thuc', filters=json.dumps({'name': self.lesson}))
        self.assertNotEqual(status, 500, body)
        self.assertNotIn('CÔNG THỨC BÍ MẬT', body)

    def test_tep_cua_hoc_vien_het_han_cung_bi_chan(self):
        frappe.db.set_value('File', self.file.name, 'owner', self.users['a'])
        frappe.set_user(self.users['a'])
        self.assertFalse(frappe.get_doc('File', self.file.name).is_downloadable())
        frappe.set_user(self.users['b'])
        self.assertTrue(frappe.get_doc('File', self.file.name).is_downloadable())

    def test_video_tep_rieng(self):
        b = frappe.get_doc('Course Lesson', self.lesson)
        b.sonneto_video = None
        b.content = json.dumps({'blocks': [{'type': 'upload', 'data': {'file_url': self.file.file_url, 'file_type': 'mp4'}}]})
        b.save(ignore_permissions=True)
        frappe.set_user(self.users['b'])
        self.assertEqual(api.bai_hoc(self.course, self.lesson)['video'], {'loai': 'tep', 'url': self.file.file_url})

    def test_tao_hai_lan_va_so_tien_may_chu(self):
        frappe.set_user(self.users['c'])
        one, two = api.tao_don(self.course), api.tao_don(self.course)
        self.assertEqual(one, two)
        self.assertEqual(api.don_hang(one['maDon'])['soTien'], 490000)
        self.assertTrue(api.don_hang(one['maDon'])['qr'].startswith('<svg'))

    def test_xac_nhan_hai_lan_chi_cap_mot(self):
        api.xac_nhan_don(self.order)
        expiry = frappe.db.get_value('LMS Enrollment', {'member': self.users['c'], 'course': self.course}, 'sonneto_het_han')
        api.xac_nhan_don(self.order)
        self.assertEqual(frappe.db.count('LMS Enrollment', {'member': self.users['c'], 'course': self.course}), 1)
        self.assertEqual(frappe.db.get_value('LMS Enrollment', {'member': self.users['c'], 'course': self.course}, 'sonneto_het_han'), expiry)
        frappe.set_user(self.users['c'])
        with self.assertRaises(frappe.ValidationError):
            api.huy_don(self.order)
        with self.assertRaises(frappe.PermissionError):
            api.xac_nhan_don(self.order)

    def test_ghi_danh_tay_truoc_xac_nhan_thanh_gia_han(self):
        old = add_days(today(), 20)
        frappe.get_doc({'doctype': 'LMS Enrollment', 'member': self.users['c'], 'course': self.course,
                        'sonneto_het_han': old, 'member_type': 'Student'}).insert(ignore_permissions=True)
        api.xac_nhan_don(self.order)
        self.assertEqual(str(frappe.db.get_value('LMS Enrollment', {'member': self.users['c'], 'course': self.course}, 'sonneto_het_han')), str(add_days(old, 30)))
        self.assertEqual(frappe.db.get_value('Sonneto Don Hang', self.order, 'loai'), 'Gia hạn')

    def test_gia_han_het_han_va_khong_tao_don_khi_con_han(self):
        frappe.set_user(self.users['a'])
        order = api.tao_don(self.course)['maDon']
        self.assertEqual(api.don_hang(order)['loai'], 'Gia hạn')
        frappe.set_user('Administrator')
        api.xac_nhan_don(order)
        self.assertEqual(frappe.db.get_value('LMS Enrollment', self.enrollments['a'], 'sonneto_het_han'), han_hoc.tinh_het_han(today(), 30))
        frappe.set_user(self.users['a'])
        with self.assertRaises(frappe.ValidationError):
            api.tao_don(self.course)

    def test_khong_sua_trang_thai_truc_tiep(self):
        d = frappe.get_doc('Sonneto Don Hang', self.order)
        d.trang_thai = 'Đã thanh toán'
        d.flags.sonneto_xac_nhan = True  # Cờ trong payload không phải quyền xác nhận.
        with self.assertRaises(frappe.ValidationError):
            d.save()

    def test_rollback_khi_xac_nhan_loi(self):
        with patch('sonneto.sonneto.doctype.sonneto_don_hang.sonneto_don_hang.SonnetoDonHang.validate', side_effect=frappe.ValidationError('Lỗi thử')):
            with self.assertRaises(frappe.ValidationError):
                api.xac_nhan_don(self.order)
        frappe.db.rollback()
        self.assertFalse(frappe.db.exists('LMS Enrollment', {'member': self.users['c'], 'course': self.course}))
        self.assertEqual(frappe.db.get_value('Sonneto Don Hang', self.order, 'trang_thai'), 'Chờ thanh toán')

    def test_ghi_chu_unique_va_gioi_han(self):
        frappe.set_user(self.users['b'])
        api.luu_ghi_chu(self.course, self.lesson, 'Bản mới')
        self.assertEqual(frappe.db.count('Sonneto Ghi Chu', {'hoc_vien': self.users['b'], 'bai': self.lesson}), 1)
        with self.assertRaises(frappe.ValidationError):
            api.luu_ghi_chu(self.course, self.lesson, 'a' * 20001)
        with self.assertRaises((frappe.DuplicateEntryError, frappe.UniqueValidationError)):
            frappe.get_doc({'doctype': 'Sonneto Ghi Chu', 'hoc_vien': self.users['b'], 'khoa': self.course,
                            'bai': self.lesson, 'noi_dung': 'trùng'}).insert(ignore_permissions=True)

    def test_danh_dau_xong_lap_lai(self):
        frappe.set_user(self.users['b'])
        one = api.danh_dau_xong(self.course, self.lesson)
        self.assertEqual(api.danh_dau_xong(self.course, self.lesson), one)
        self.assertEqual(one['daHoc'], 1)

    def test_khong_tu_ghi_danh_mien_phi(self):
        frappe.set_user(self.users['c'])
        for values in ({}, {'enrollment_from_batch': 'gia-mao'}, {'sonneto_het_han': '2099-01-01'}):
            # Mã nhóm bịa bị Frappe chặn trước bằng lỗi liên kết, cũng là không ghi danh được.
            with self.assertRaises((frappe.PermissionError, frappe.LinkValidationError)):
                frappe.get_doc({'doctype': 'LMS Enrollment', 'member': self.users['c'], 'course': self.course, **values}).insert(ignore_permissions=True)

    def test_khoa_chua_co_hoc_phi_khong_thanh_mien_phi(self):
        frappe.set_user('Administrator')
        khoa = frappe.get_doc({'doctype': 'LMS Course', 'title': self.prefix + ' chua gia', 'short_introduction': 'x',
                               'description': 'x', 'published': 1, 'instructors': [{'instructor': 'Administrator'}]}).insert(ignore_permissions=True).name
        try:
            frappe.set_user(self.users['c'])
            with self.assertRaises(frappe.PermissionError):
                frappe.get_doc({'doctype': 'LMS Enrollment', 'member': self.users['c'], 'course': khoa}).insert(ignore_permissions=True)
        finally:
            frappe.set_user('Administrator')
            frappe.delete_doc('LMS Course', khoa, force=True, ignore_permissions=True)

    def test_khung_trang_rieng_khong_lo_du_lieu(self):
        # Hết hạn vẫn mở được khung trang để giao diện mời gia hạn, nhưng không có nội dung bài.
        from sonneto.seo import lap_context
        frappe.set_user(self.users['c'])
        c = lap_context(f'/hoc/{self.course}/{self.lesson}')
        self.assertIn('noindex', c['robots'])
        self.assertNotIn('NỘI DUNG RIÊNG', str(c))
        self.assertNotIn('CÔNG THỨC BÍ MẬT', str(c))

    def test_khong_tu_sua_han_hoc(self):
        frappe.set_user(self.users['a'])
        d = frappe.get_doc('LMS Enrollment', self.enrollments['a'])
        d.sonneto_het_han = '2099-01-01'
        with self.assertRaises(frappe.PermissionError):
            d.save(ignore_permissions=True)

    def test_404_noindex_sitemap(self):
        from sonneto.seo import lap_context
        from sonneto.www.sitemap import get_context
        frappe.set_user('Guest')
        self.assertIn('noindex', lap_context('/')['robots'])
        self.assertIn('noindex', lap_context('/khoa-cua-toi')['robots'])
        with self.assertRaises(frappe.DoesNotExistError):
            lap_context('/lop/khong-ton-tai-' + self.prefix)
        self.assertEqual(get_context(frappe._dict()).links, [])
        for path in ('/lop/khong-ton-tai-' + self.prefix, '/so-tay/khong-ton-tai-' + self.prefix):
            status, _ = self.http(path)
            self.assertEqual(status, 404)
        frappe.set_user('Administrator')
        cd = frappe.get_single('Sonneto Cai Dat')
        cd.lap_chi_muc = 1
        cd.save()
        links = [r['loc'] for r in get_context(frappe._dict()).links]
        self.assertIn('https://sonneto.test/lop/' + self.course, links)
        self.assertFalse(any('/hoc/' in u or '/dat-mua/' in u for u in links))
        frappe.db.set_value('LMS Course', self.course, 'published', 0)
        self.assertNotIn('https://sonneto.test/lop/' + self.course, [r['loc'] for r in get_context(frappe._dict()).links])
        with self.assertRaises(frappe.DoesNotExistError):
            lap_context('/lop/' + self.course)

    def test_trang_ghep_that(self):
        # Trang Frappe dựng ra phải là bản build Vue kèm metadata, không phải trang LMS hay Jinja sót.
        from pathlib import Path
        for path, h1 in (('/', 'Tủ lớp học Sonneto'), ('/lop/' + self.course, self.prefix), ('/so-tay', 'Sổ tay trong bếp'),
                         ('/cho-quan', 'Làm bánh cho quán'), ('/khoa-cua-toi', 'Khoá của tôi')):
            status, body = self.http(path)
            self.assertEqual(status, 200, path)
            self.assertIn('<h1>' + h1 + '</h1>', body, path)
            self.assertEqual(body.count('id="app"'), 1, path)
            self.assertIn('<link rel="canonical" href="https://sonneto.test' + path + '">', body, path)
            self.assertRegex(body, r'window\.csrf_token = "[^"]+";', path)
            self.assertNotIn('{{', body, path)
            ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', body, re.S).group(1)
            json.loads(ld)
            tep = re.findall(r'/assets/sonneto/frontend/(assets/[^"]+)', body)
            self.assertEqual(len(tep), 2, path)
            for t in tep:
                self.assertTrue(Path(frappe.get_app_path('sonneto', 'public', 'frontend', t)).is_file(), t)

    def test_canonical_khong_bi_frappe_ghi_de(self):
        from sonneto.trang import TrangSonneto
        renderer = TrangSonneto('sonneto')
        renderer.context = frappe._dict(canonical='https://sonneto.test/lop/' + self.course)
        renderer.set_missing_values()
        self.assertEqual(renderer.context.canonical, 'https://sonneto.test/lop/' + self.course)

    def test_kiem_video_va_phieu_khi_luu(self):
        lesson = frappe.get_doc('Course Lesson', self.lesson)
        lesson.sonneto_video = 'http://player.vimeo.com/video/123'
        with self.assertRaises(frappe.ValidationError):
            lesson.save()
        course = frappe.get_doc('LMS Course', self.course)
        course.sonneto_phieu_thu = '{"cauHoi": "Thiếu đáp án"}'
        with self.assertRaises(frappe.ValidationError):
            course.save()

    def test_sitemap_http(self):
        status, body = self.http('/sitemap.xml')
        self.assertEqual(status, 200, body)
        self.assertIn('<urlset', body)
        self.assertNotIn('<loc>', body)

    def concurrent(self, user, action):
        barrier = Barrier(2)
        def run():
            frappe.init(site=self.site, sites_path=self.sites_path)
            frappe.connect()
            try:
                frappe.set_user(user)
                barrier.wait(timeout=15)
                result = action()
                frappe.db.commit()
                return result
            except BaseException:
                frappe.db.rollback()
                raise
            finally:
                frappe.destroy()
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(run) for _ in range(2)]
            return [job.result(timeout=30) for job in jobs]

    def test_zz_dong_thoi_tao_va_xac_nhan_don(self):
        one, two = self.concurrent(self.users['race'], lambda: api.tao_don(self.course))
        self.assertEqual(one, two)
        self.concurrent('Administrator', lambda: api.xac_nhan_don(one['maDon']))
        frappe.db.rollback()  # Mở snapshot mới sau hai transaction của worker.
        filters = {'member': self.users['race'], 'course': self.course}
        self.assertEqual(frappe.db.count('LMS Enrollment', filters), 1)
        self.assertEqual(frappe.db.get_value('LMS Enrollment', filters, 'sonneto_het_han'), han_hoc.tinh_het_han(today(), 30))

    def test_zz_dong_thoi_ghi_chu(self):
        self.concurrent(self.users['notes'], lambda: api.luu_ghi_chu(self.course, self.lesson, 'Ghi đồng thời'))
        frappe.db.rollback()
        self.assertEqual(frappe.db.count('Sonneto Ghi Chu', {'hoc_vien': self.users['notes'], 'bai': self.lesson}), 1)
