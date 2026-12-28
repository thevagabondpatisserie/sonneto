import unittest
from sonneto.vietqr import crc16, tao_chuoi, tlv


def doc_tlv(raw):
    out = {}
    while raw:
        tag, size = raw[:2], int(raw[2:4])
        value, raw = raw[4:4 + size], raw[4 + size:]
        if len(value) != size or tag in out:
            raise AssertionError('TLV không hợp lệ')
        out[tag] = value
    return out


class TestVietQR(unittest.TestCase):
    def test_crc_vector_chuan(self):
        self.assertEqual(crc16('123456789'), '29B1')
        self.assertEqual(crc16(''), 'FFFF')

    def test_cau_truc_chuyen_khoan(self):
        raw = tao_chuoi('970436', '123456789', 490000, 'SNT TEST01')
        tags = doc_tlv(raw)
        self.assertEqual(tags['00'], '01')
        self.assertEqual(tags['01'], '12')
        self.assertEqual(tags['53'], '704')
        self.assertEqual(tags['54'], '490000')
        self.assertEqual(tags['58'], 'VN')
        self.assertEqual(tags['63'], crc16(raw[:-4]))
        merchant = doc_tlv(tags['38'])
        self.assertEqual(merchant['00'], 'A000000727')
        self.assertEqual(merchant['02'], 'QRIBFTTA')
        self.assertEqual(doc_tlv(merchant['01']), {'00': '970436', '01': '123456789'})
        self.assertEqual(doc_tlv(tags['62']), {'08': 'SNT TEST01'})

    def test_tlv_dem_byte(self):
        self.assertEqual(tlv('01', 'ế'), '0103ế')
        with self.assertRaises(ValueError):
            tlv('01', 'x' * 100)

    def test_du_lieu_sai(self):
        for args in (('123', '1234', 1, 'SNT A'), ('970436', '', 1, 'SNT A'), ('970436', '1234', 0, 'SNT A'), ('970436', '1234', 10, 'có dấu'), ('970436', '1234', 1, 'A' * 26)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                tao_chuoi(*args)
