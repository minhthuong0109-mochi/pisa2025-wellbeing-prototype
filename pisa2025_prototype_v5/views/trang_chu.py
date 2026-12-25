# -*- coding: utf-8 -*-
"""Trang chủ."""
import pandas as pd
import streamlit as st
from core.loader import load, so, pt
from core.ui import LIMITS, disclaimer_bar

d = load()
m = d["meta"]

st.title("Gặp em nào trước?")
st.caption("Bản thử nghiệm trên dữ liệu khảo sát PISA 2025 Việt Nam")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Học sinh trong dữ liệu", so(m["n_students"]))
c2.metric("Trường", f"{m['n_schools']}")
c3.metric("Em tự chấm hài lòng thấp", so(m["n_positive"]))
c4.metric("Tỷ lệ trong mẫu", pt(m["n_positive"] / m["n_students"], 1))

st.markdown(
    """
Mỗi đợt chỉ đủ người và đủ giờ để gặp riêng một phần học sinh. Với số lượt gặp có hạn,
nên gặp ai trước, và các vùng có được gặp đều không?

Ứng dụng minh họa cách trả lời hai câu hỏi đó bằng dữ liệu khảo sát. Hài lòng thấp là
khi học sinh tự chấm mức hài lòng với cuộc sống từ 0 đến 4 trên thang 10.
"""
)

c1, c2, c3 = st.columns(3)
with c1:
    st.markdown("**Danh sách gặp**")
    st.caption("Với số lượt gặp đã chọn, nên gặp những em nào.")
with c2:
    st.markdown("**Nên hỏi gì trước**")
    st.caption("Điều gì khiến mô hình xếp một em lên trước danh sách.")
with c3:
    st.markdown("**Chia suất giữa các vùng**")
    st.caption("Chia theo số học sinh mỗi vùng thì được gì, mất gì.")

st.caption("Chọn ở thanh bên trái.")

st.divider()

with st.expander("Cần biết trước khi dùng"):
    st.markdown(LIMITS)

checks = m.get("hard_checks")
warns = m.get("warnings")
with st.expander("Nguồn số liệu"):
    st.markdown(
        f"""
Số liệu lấy từ khảo sát PISA 2025 tại Việt Nam: {so(m['n_students'])} học sinh ở
{m['n_schools']} trường. Ứng dụng đọc kết quả có sẵn của nghiên cứu, không chạy lại mô hình.

Bộ số liệu dựng ngày {m['built_at'][:10]}.
"""
    )
    if checks:
        n_pass = sum(1 for c in checks if c.get("status") == "PASS")
        st.caption(f"Qua {n_pass}/{len(checks)} bước kiểm tra khi dựng số liệu.")
        st.dataframe(pd.DataFrame(checks), width="stretch", hide_index=True)
        if warns:
            st.caption("Các mục sau chưa kiểm tra được vì thiếu tệp đối chiếu.")
            st.dataframe(pd.DataFrame(warns), width="stretch", hide_index=True)
    elif "rq1_crosscheck_max_abs_diff" in m:
        st.caption(
            f"Chênh lệch lớn nhất khi đối chiếu lại với báo cáo: "
            f"{m['rq1_crosscheck_max_abs_diff']:.5f}."
        )

disclaimer_bar()
