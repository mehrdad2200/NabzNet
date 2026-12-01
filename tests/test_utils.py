import datetime

import pytest

from nabznet.geodata import world_cells
from nabznet.qr import qr_matrix
from nabznet.utils import fmt_bytes, g2j, j2g, jalali_month_len, split_rate


def test_jalali_roundtrip():
    for y in range(1395, 1415):
        for m in range(1, 13):
            for d in (1, 15, jalali_month_len(y, m)):
                assert g2j(*j2g(y, m, d)) == (y, m, d)


def test_known_jalali_date():
    assert j2g(1405, 9, 1) == (2026, 11, 22)
    assert datetime.date(*j2g(1405, 1, 1)) == datetime.date(2026, 3, 21)


def test_fmt_bytes():
    assert fmt_bytes(1536).startswith("1.5")
    assert "GB" in fmt_bytes(5 * 1024 ** 3) or "گیگ" in fmt_bytes(5 * 1024 ** 3)


def test_split_rate_returns_number_and_unit():
    s, u = split_rate(2.5 * 1024 * 1024)
    assert float(s) > 0 and u


def test_qr_matrix_is_square_with_finder_patterns():
    m = qr_matrix("http://192.168.1.6:8765/?t=8ddxfwck")
    n = len(m)
    assert n == 29 and all(len(r) == n for r in m)
    for (x, y) in ((0, 0), (n - 7, 0), (0, n - 7)):            # three finder squares
        assert m[y][x] and m[y][x + 6] and m[y + 6][x] and not m[y + 1][x + 1]


def test_qr_roundtrip_with_opencv():
    cv2 = pytest.importorskip("cv2")
    np = pytest.importorskip("numpy")
    text = "http://10.0.0.5:8765/?t=abcdefghjkmn"
    m = qr_matrix(text)
    n, s = len(m), 8
    img = np.full(((n + 8) * s,) * 2, 255, np.uint8)
    for y in range(n):
        for x in range(n):
            if m[y][x]:
                img[(y + 4) * s:(y + 5) * s, (x + 4) * s:(x + 5) * s] = 0
    assert cv2.QRCodeDetector().detectAndDecode(img)[0] == text


def test_world_mask_has_land():
    cells = world_cells()
    assert 4000 < len(cells) < 8000
