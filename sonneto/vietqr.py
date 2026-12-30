"""VietQR chuyển khoản NAPAS, EMVCo TLV và CRC16/CCITT-FALSE.

CRC là mã kiểm lỗi truyền dữ liệu, không phải cơ chế bảo mật.
"""
import re
from sonneto.noi_dung import hoc_phi


def crc16(value):
    crc = 0xFFFF
    for byte in value.encode("utf-8"):
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return f"{crc:04X}"


def tlv(tag, value):
    size = len(value.encode("utf-8"))
    if not re.fullmatch(r"[0-9]{2}", tag) or size > 99:
        raise ValueError("Trường VietQR quá dài hoặc sai mã.")
    return f"{tag}{size:02d}{value}"


def tao_chuoi(bin_ngan_hang, tai_khoan, so_tien, noi_dung):
    if not re.fullmatch(r"[0-9]{6}", bin_ngan_hang or ""):
        raise ValueError("Mã BIN ngân hàng phải có 6 chữ số.")
    if not re.fullmatch(r"[A-Za-z0-9]{1,19}", tai_khoan or ""):
        raise ValueError("Số tài khoản cần từ 1 đến 19 chữ hoặc số.")
    if not re.fullmatch(r"[A-Z0-9 ]{1,25}", noi_dung or ""):
        raise ValueError("Nội dung chuyển khoản chỉ gồm chữ in hoa không dấu và số, tối đa 25 ký tự.")
    amount = hoc_phi(so_tien)
    if not amount:
        raise ValueError("Số tiền chuyển khoản phải lớn hơn 0.")
    beneficiary = tlv("00", bin_ngan_hang) + tlv("01", tai_khoan)
    merchant = tlv("00", "A000000727") + tlv("01", beneficiary) + tlv("02", "QRIBFTTA")
    payload = tlv("00", "01") + tlv("01", "12") + tlv("38", merchant) + tlv("53", "704") + tlv("54", str(amount)) + tlv("58", "VN") + tlv("62", tlv("08", noi_dung)) + "6304"
    return payload + crc16(payload)


def ve_svg(payload):
    # omithw ghi viewBox thay cho cỡ cố định, để mã co giãn theo trang mà không bị cắt viền.
    # PyQRCode đã là dependency của cả Frappe 15 và 16.
    import io
    import pyqrcode
    out = io.BytesIO()
    pyqrcode.create(payload, error="M", encoding="utf-8").svg(out, scale=5, xmldecl=False, svgns=True, omithw=True)
    return out.getvalue().decode("utf-8")
