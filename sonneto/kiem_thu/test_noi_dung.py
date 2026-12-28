import json
import unittest
from sonneto.noi_dung import hoc_phi, phieu_thu, video_nhung, json_an_toan, MA_MAU


class TestNoiDung(unittest.TestCase):
    def test_video_youtube_doi_nocookie(self):
        for link in ('https://www.youtube.com/watch?v=abcdefghijk', 'https://youtu.be/abcdefghijk?t=12', 'https://youtube.com/shorts/abcdefghijk'):
            self.assertEqual(video_nhung(link), 'https://www.youtube-nocookie.com/embed/abcdefghijk')

    def test_video_allowlist(self):
        for link in ('https://player.vimeo.com/video/123', 'https://iframe.mediadelivery.net/embed/1/abc', 'https://player.vdocipher.com/v2/?otp=abc', 'https://youtube-nocookie.com/embed/abcdefghijk'):
            self.assertEqual(video_nhung(link), link)
        self.assertIsNone(video_nhung(''))

    def test_video_tu_choi_url_gia(self):
        for link in ('http://player.vimeo.com/video/1', 'https://player.vimeo.com.evil.test/1', 'https://evil.test/player.vimeo.com', 'javascript:alert(1)', 'https://player.vimeo.com@evil.test/1', 'https://a@player.vimeo.com/video/1', 'https://player.vimeo.com:444/video/1', '//player.vimeo.com/video/1', 'https://player.vimeo.com\\@evil.test/1', 'https://player.vimeo.com/\nvideo', 'https://youtube.com/watch?v=bad'):
            with self.subTest(link=link), self.assertRaises(ValueError):
                video_nhung(link)

    def test_phieu_thu_dung(self):
        p = {'cauHoi': 'Chọn cách làm?', 'dapAn': ['A', 'B'], 'dung': 1, 'giaiThich': 'Vì đúng.'}
        self.assertEqual(phieu_thu(json.dumps(p)), p)
        self.assertIsNone(phieu_thu(''))

    def test_phieu_thu_sai(self):
        p = {'cauHoi': 'Chọn?', 'dapAn': ['A', 'B'], 'dung': 0, 'giaiThich': 'Vì đúng.'}
        for value in ('[]', '{}', 'hỏng', {**p, 'dung': True}, {**p, 'dung': -1}, {**p, 'dung': 2}, {**p, 'dapAn': ['A']}, {**p, 'cauHoi': ''}, {**p, 'congThuc': 'không được kèm'}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                phieu_thu(value)

    def test_hoc_phi_vnd(self):
        self.assertEqual(hoc_phi('490000.00'), 490000)
        self.assertIsNone(hoc_phi(None))
        self.assertIsNone(hoc_phi(0))
        for value in (-1, '0.1', 'NaN', 'Infinity', 'abc'):
            with self.assertRaises(ValueError):
                hoc_phi(value)

    def test_json_ld_khong_dong_script(self):
        raw = {'name': '</script><img src=x onerror=alert(1)>\u2028&'}
        result = json_an_toan(raw)
        self.assertNotIn('<', result)
        self.assertNotIn('&', result)
        self.assertEqual(json.loads(result), raw)

    def test_mau_b10(self):
        self.assertEqual(set(MA_MAU.values()), {'mint', 'dao', 'hong', 'vang', 'xanh', 'kem'})
