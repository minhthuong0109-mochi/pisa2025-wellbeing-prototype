# -*- coding: utf-8 -*-
"""Thanh điều khiển dùng chung và các khối cảnh báo hiện ở mọi trang."""
import streamlit as st
from core.loader import load, so, STRATEGY_NAME, unstable_groups

BUDGET_LABEL = {0.05: "5%", 0.10: "10%", 0.15: "15%", 0.20: "20%"}

LIMITS = """
Đây không phải công cụ chẩn đoán. Kết quả chỉ là gợi ý thứ tự gặp trước, gặp sau.

"Hài lòng thấp" nghĩa là học sinh tự chấm mức hài lòng với cuộc sống từ 0 đến 4 trên
thang 10. Điều đó không có nghĩa em đang trầm cảm, hay chắc chắn cần hỗ trợ. Muốn biết
em có cần hỗ trợ không thì phải gặp và hỏi.

Phần giải thích cho biết điều gì khiến mô hình xếp một em lên trước. Nó không cho biết
nguyên nhân, cũng không cho biết biện pháp nào sẽ có tác dụng.

Danh sách xếp chung học sinh của nhiều trường. Kết quả có thể khác nếu một trường chỉ
xếp học sinh của riêng mình.

Các tỷ lệ được tính có trọng số khảo sát trên dữ liệu đã có sẵn câu trả lời, nên không
đổi thẳng ra số em được. Ứng dụng chưa thử trên học sinh mới và chưa dùng ở trường nào.

Mỗi học sinh hiển thị bằng mã thay thế. Mã gốc không nằm trong ứng dụng.
"""


def sidebar_controls(**_):
    d = load()
    st.sidebar.markdown("### Thiết lập")

    k = st.sidebar.select_slider(
        "Gặp được bao nhiêu phần trăm học sinh",
        options=d["meta"]["budgets"],
        value=0.10,
        format_func=lambda x: BUDGET_LABEL.get(x, f"{x:.0%}"),
        help="Tính theo tỷ lệ trên tổng số học sinh.",
    )

    strat = st.sidebar.radio(
        "Cách chia suất",
        options=["global", "regional"],
        format_func=lambda s: STRATEGY_NAME[s],
        help="Cách thứ nhất chỉ xét điểm ưu tiên. Cách thứ hai chia số lượt gặp theo "
             "số học sinh của từng vùng.",
    )

    st.sidebar.divider()
    with st.sidebar.expander("Cần biết trước khi dùng"):
        st.markdown(LIMITS)

    st.sidebar.caption(
        f"{so(d['meta']['n_students'])} học sinh · {d['meta']['n_schools']} trường"
    )
    return d, k, strat, d["meta"]["repeats"][0]


def support_warning(d):
    bad = unstable_groups(d["support"])
    if bad.empty:
        return
    n = int(bad.n_students.sum())
    st.warning(
        f"Có {so(n)} em thiếu thông tin hoàn cảnh gia đình. Các em vẫn được xếp hạng, "
        f"nhưng nhóm này quá ít để biết có bị thiệt thòi hay không.",
        icon="⚠️",
    )


def disclaimer_bar():
    st.caption(
        "Bản thử nghiệm phục vụ nghiên cứu. Không phải công cụ chẩn đoán. "
        "Việc hỗ trợ ai và hỗ trợ thế nào do người có trách nhiệm quyết định."
    )
