# -*- coding: utf-8 -*-
"""Màn hình 2 — Nên hỏi gì trước."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from core.loader import feature_label, region_label, value_text, so
from core.ui import sidebar_controls, disclaimer_bar


POS, NEG = "#C0504D", "#4472C4"

d, k, strat, rep = sidebar_controls()
CHU_DE = ["BULLIED", "FAMSUP", "TEACHSUP", "FEELSAFE"]

st.title("Nên hỏi em này về điều gì trước?")

st.info(
    "Phần này cho biết điều gì khiến mô hình xếp một em lên trước, để gợi ý câu hỏi mở "
    "đầu buổi gặp. Đây không phải nguyên nhân khiến em kém hài lòng."
)

left, right = st.columns([1, 1.15], gap="large")

with left:
    st.subheader("Trên toàn bộ học sinh")
    g = d["shap_global"].copy()
    g["nhan"] = g.feature.map(feature_label)
    g = g.sort_values("mean_abs_shap")

    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    ax.barh(g.nhan, g.mean_abs_shap, color="#4472C4")
    ax.set_xlabel("Mức ảnh hưởng tới thứ tự ưu tiên")
    ax.tick_params(labelsize=9)
    ax.set_xticks([])
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)

    st.success(
        "Bốn chủ đề nên hỏi trước: chuyện bị bắt nạt, hỗ trợ từ gia đình, hỗ trợ của giáo "
        "viên trong lớp khoa học và cảm giác an toàn ở trường. Đây là những điều ảnh "
        "hưởng nhiều nhất tới thứ tự của mô hình."
    )

with right:
    st.subheader("Từng em một")

    students, sel = d["students"], d["selection"]
    chosen_ids = sel[(sel.strategy == strat) & (sel.budget == k)
                     & (sel["repeat"] == rep)].anon_id.unique()
    mode = st.radio("Chọn trong", ["Danh sách gặp", "Tất cả học sinh"],
                    horizontal=True, label_visibility="collapsed")
    pool = sorted(chosen_ids) if mode == "Danh sách gặp" else sorted(students.anon_id)
    sid = st.selectbox(f"Mã học sinh ({so(len(pool))} em)", pool, index=0)

    bp = d["base_pred"]
    row = bp[bp.anon_id == sid].iloc[0]
    sh = d["shap_local"]
    s = sh[sh.anon_id == sid].sort_values("shap_value", key=abs, ascending=True)
    info = students[students.anon_id == sid].iloc[0]

    m1, m2 = st.columns(2)
    m1.metric("Mức ưu tiên của em này", so(row.predicted_output, 3))
    m2.metric("Mức nền của mô hình", so(row.base_value, 3))

    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    labels, vals = [], []
    for _, rr in s.iterrows():
        txt = value_text(rr.feature, rr.observed_value, bool(rr.observed_missing))
        labels.append(f"{feature_label(rr.feature)}: {txt}")
        vals.append(rr.shap_value)
    ax.barh(labels, vals, color=[POS if v > 0 else NEG for v in vals])
    ax.axvline(0, color="#444", lw=0.8)
    ax.set_xlabel("← kéo xuống sau        đẩy lên trước →")
    ax.set_xticks([])
    ax.tick_params(labelsize=9)
    for sp in ("top", "right", "left", "bottom"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)

    # Chỉ gợi ý trong bốn chủ đề có thể trao đổi, em có trả lời, và đang đẩy em lên trước.
    hoi = s[s.feature.isin(CHU_DE) & (s.shap_value > 0) & (s.observed_missing == 0)]
    if hoi.empty:
        st.info(
            "Với em này, không chủ đề nào trong bốn chủ đề trên nổi lên. Nên mở đầu "
            "bằng câu hỏi chung về việc học và cuộc sống ở trường."
        )
    else:
        top = hoi.loc[hoi.shap_value.idxmax()]
        top_txt = value_text(top.feature, top.observed_value)
        st.success(
            f"Có thể mở đầu bằng chủ đề: {feature_label(top.feature).lower()} "
            f"(em trả lời ở mức {top_txt}). Hãy hỏi em trước khi kết luận."
        )
    st.caption(
        "Thanh đỏ là những điều khiến em được xếp lên trước, thanh xanh là những điều "
        "kéo em xuống. Các mức cao, thấp, trung bình tính theo thang chuẩn hóa của PISA. "
        f"Vùng: {region_label(info.region)}."
    )

    if s.observed_missing.any():
        miss = ", ".join(feature_label(f).lower() for f in s[s.observed_missing == 1].feature)
        st.warning(
            f"Em này thiếu số liệu ở phần: {miss}. Mô hình tạm điền một giá trị "
            f"thay thế, nên phần đó không phản ánh câu trả lời của em.",
            icon="⚠️",
        )

disclaimer_bar()
