# -*- coding: utf-8 -*-
"""Màn hình 1 — Danh sách gặp."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd
import streamlit as st

from core.loader import region_label, so, pt, ESCS_NAME, GENDER_NAME
from core.ui import sidebar_controls, support_warning, disclaimer_bar


d, k, strat, rep = sidebar_controls()

st.title("Danh sách gặp")

students, ranks, sel = d["students"], d["ranks"], d["selection"]
r = ranks[ranks["repeat"] == rep]
chosen = sel[(sel.strategy == strat) & (sel.budget == k) & (sel["repeat"] == rep)]
tbl = (r.merge(students, on="anon_id", how="left")
         .merge(chosen[["anon_id", "share"]], on="anon_id", how="left"))
tbl["duoc_chon"] = tbl["share"].notna()

# Số suất trên trang này là trung bình qua các lần lặp, cùng cách tính với Bảng 4.9.
n_rep = len(d["meta"]["repeats"])
chosen_all = sel[(sel.strategy == strat) & (sel.budget == k)]
n_seat = len(chosen_all) / n_rep
ov = d["metrics_overall"]
cur = ov[(ov.strategy == strat) & (ov.budget == k)].iloc[0]
hit = cur.overall_recall

c1, c2, c3 = st.columns(3)
c1.metric("Số lượt gặp", so(n_seat))
c2.metric("Tiếp cận được nhóm hài lòng thấp", pt(hit))
c3.metric("Nếu chọn ngẫu nhiên", pt(k))

st.success(
    f"Với {so(n_seat)} lượt gặp, danh sách này tiếp cận khoảng {pt(hit)} nhóm học sinh "
    f"tự chấm hài lòng thấp trong dữ liệu khảo sát. Chọn ngẫu nhiên cùng số lượt thì "
    f"được khoảng {pt(k)}."
)

st.info(
    f"Khoảng {pt(1 - hit)} nhóm này không có tên trong danh sách. Vì vậy vẫn cần giữ "
    f"kênh để học sinh tự tìm đến và để giáo viên giới thiệu."
)

support_warning(d)

tab1, tab2 = st.tabs(["Danh sách", "Phân bổ theo vùng"])

with tab1:
    only_sel = st.checkbox("Chỉ hiện những em trong danh sách gặp", value=True)
    view = tbl[tbl.duoc_chon] if only_sel else tbl
    view = view.sort_values("score", ascending=False).head(500).reset_index(drop=True)
    show = pd.DataFrame({
        "Thứ tự": np.arange(1, len(view) + 1),
        "Mã học sinh": view.anon_id,
        "Điểm ưu tiên": view.score.map(lambda v: so(v, 3)),
        "Vùng": view.region.map(region_label),
        "Giới tính": view.gender.map(GENDER_NAME),
        "Hoàn cảnh gia đình": view.escs_group.map(ESCS_NAME).fillna(view.escs_group),
        "Trong danh sách": np.where(view.duoc_chon, "Có", "Không"),
    })
    st.dataframe(show, width="stretch", hide_index=True, height=420)
    st.caption(
        "Danh sách minh họa lấy từ một lần chia dữ liệu. Hiện tối đa 500 em, xếp theo điểm ưu tiên từ cao xuống thấp. Mã học sinh là mã "
        "thay thế. Có tên trong danh sách không có nghĩa là em chắc chắn cần hỗ trợ."
    )

with tab2:
    suat = (chosen_all.merge(students[["anon_id", "region"]], on="anon_id")
                      .groupby("region").size() / n_rep)
    by_reg = students.groupby("region").size().rename("hoc_sinh").reset_index()
    by_reg["duoc_chon"] = by_reg.region.map(suat).fillna(0.0)
    by_reg["ty_le"] = by_reg.duoc_chon / by_reg.hoc_sinh
    by_reg["Vùng"] = by_reg.region.map(region_label)

    st.dataframe(
        pd.DataFrame({
            "Vùng": by_reg["Vùng"],
            "Học sinh": by_reg.hoc_sinh.map(so),
            "Số lượt gặp": by_reg.duoc_chon.map(lambda v: so(v, 1)),
            "Phần trong tổng số lượt": (by_reg.duoc_chon / n_seat).map(lambda v: pt(v, 2)),
            "Tỷ lệ được gặp": by_reg.ty_le.map(lambda v: pt(v, 1)),
        }),
        width="stretch", hide_index=True,
    )

    st.caption(
        f"Số lượt gặp là trung bình của {n_rep} lần chia dữ liệu, giống Bảng 4.9 trong đề án, "
        f"nên có số lẻ. Trang này đếm theo đầu học sinh, không dùng trọng số khảo sát."
    )

    lo = by_reg.loc[by_reg.ty_le.idxmin()]
    hi = by_reg.loc[by_reg.ty_le.idxmax()]
    if strat == "regional":
        st.success(
            f"Mỗi vùng được chia số suất tương ứng với số học sinh của vùng, nên tỷ lệ "
            f"được gặp gần như nhau: từ {pt(lo.ty_le, 1)} đến "
            f"{pt(hi.ty_le, 1)}."
        )
    else:
        st.warning(
            f"Cách chia này chỉ nhìn điểm ưu tiên, nên các vùng được gặp không đều: "
            f"{hi['Vùng']} được gặp {pt(hi.ty_le, 1)} học sinh, {lo['Vùng']} "
            f"{pt(lo.ty_le, 1)}. Mục Chia suất giữa các vùng so sánh với cách chia còn lại.",
            icon="⚠️",
        )

disclaimer_bar()
