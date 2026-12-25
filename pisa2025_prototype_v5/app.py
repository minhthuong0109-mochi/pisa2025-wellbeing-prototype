# -*- coding: utf-8 -*-
"""Ứng dụng thử nghiệm: ưu tiên tiếp cận hỗ trợ học sinh.

Chạy:  streamlit run app.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st

st.set_page_config(
    page_title="Ưu tiên tiếp cận hỗ trợ học sinh",
    page_icon="📘",
    layout="wide",
)

trang = st.navigation([
    st.Page("views/trang_chu.py",  title="Trang chủ",                 icon="🏠", default=True),
    st.Page("views/danh_sach.py",  title="Danh sách gặp",             icon="📋"),
    st.Page("views/hoi_gi_truoc.py", title="Nên hỏi gì trước",        icon="🔍"),
    st.Page("views/chia_suat.py",  title="Chia suất giữa các vùng",   icon="⚖️"),
])
trang.run()
