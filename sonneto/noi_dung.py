"""Kiểm dữ liệu công khai và video, không phụ thuộc Frappe."""
import json
import re
from decimal import Decimal, InvalidOperation
from urllib.parse import parse_qs, urlsplit, urlunsplit

MA_MAU = {"Pistachio": "mint", "Cacao": "dao", "Dâu": "hong", "Bơ": "vang", "Mâm xôi": "xanh", "Kem": "kem"}
MAY_CHU_VIDEO = {"youtube-nocookie.com", "www.youtube-nocookie.com", "player.vimeo.com", "iframe.mediadelivery.net", "player.vdocipher.com"}


def hoc_phi(value):
    try:
        so = Decimal(str(value or 0))
    except InvalidOperation:
        raise ValueError("Học phí phải là số nguyên đồng Việt Nam.")
    if not so.is_finite() or so < 0 or so != so.to_integral_value() or so > 999999999999:
        raise ValueError("Học phí phải là số nguyên đồng Việt Nam, không âm.")
    return int(so) or None


def video_nhung(value):
    if not value:
        return None
    if not isinstance(value, str) or re.search(r'[\s\\\x00-\x1f\x7f]', value):
        raise ValueError("Đường video không hợp lệ.")
    try:
        u = urlsplit(value)
        if u.scheme != "https" or u.username or u.password or u.port not in (None, 443):
            raise ValueError
        host = u.hostname
    except ValueError:
        raise ValueError("Video phải dùng đường https của máy chủ được cho phép.")
    if host in {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}:
        code = u.path.strip("/") if host == "youtu.be" else parse_qs(u.query).get("v", [""])[0]
        if u.path.startswith(("/embed/", "/shorts/")):
            code = u.path.split("/")[2]
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", code):
            raise ValueError("Không đọc được mã video YouTube.")
        return "https://www.youtube-nocookie.com/embed/" + code
    if host not in MAY_CHU_VIDEO or not u.path or u.path == "/":
        raise ValueError("Máy chủ video chưa được cho phép.")
    if host.endswith("youtube-nocookie.com") and not re.fullmatch(r"/embed/[A-Za-z0-9_-]{11}", u.path):
        raise ValueError("Video YouTube phải là đường nhúng.")
    return urlunsplit(("https", host, u.path, u.query, ""))


def phieu_thu(value):
    if value in (None, ""):
        return None
    try:
        p = json.loads(value) if isinstance(value, str) else value
    except (TypeError, ValueError):
        raise ValueError("Phiếu thử tay phải là JSON hợp lệ.")
    if not isinstance(p, dict) or set(p) != {"cauHoi", "dapAn", "dung", "giaiThich"}:
        raise ValueError("Phiếu thử tay cần cauHoi, dapAn, dung, giaiThich.")
    if any(not isinstance(p[k], str) or not p[k].strip() or len(p[k]) > 2000 for k in ("cauHoi", "giaiThich")):
        raise ValueError("Câu hỏi và giải thích cần từ 1 đến 2.000 ký tự.")
    if not isinstance(p["dapAn"], list) or not 2 <= len(p["dapAn"]) <= 8 or any(not isinstance(a, str) or not a.strip() or len(a) > 500 for a in p["dapAn"]):
        raise ValueError("Phiếu thử tay cần từ 2 đến 8 đáp án, mỗi đáp án tối đa 500 ký tự.")
    if type(p["dung"]) is not int or not 0 <= p["dung"] < len(p["dapAn"]):
        raise ValueError("Đáp án đúng là chỉ số bắt đầu từ 0.")
    return p


def json_an_toan(value):
    """JSON đặt trong thẻ script không được đóng thẻ hay mở HTML mới."""
    return json.dumps(value, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
