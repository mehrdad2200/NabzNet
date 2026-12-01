# -*- coding: utf-8 -*-
"""راه‌انداز بدون کنسول: دو بار کلیک یا  pythonw run_nabznet.pyw  (خودش درخواست Administrator می‌کند)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from nabznet.main import main  # noqa: E402

if __name__ == "__main__":
    main()
