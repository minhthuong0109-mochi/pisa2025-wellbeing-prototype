# -*- coding: utf-8 -*-
"""Màn hình 3 — Chia suất giữa các vùng."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from core.loader import region_label, so, pt, ESCS_NAME, GENDER_NAME, STRATEGY_NAME
from core.ui import sidebar_controls, support_warning, disclaimer_bar


d, k, strat, _ = sidebar_controls()

st.title("Chia suất giữa các vùng")

ov = d["metrics_overall"]
cur = ov[(ov.strategy == strat) & (ov.budget == k)].iloc[0]
gl = ov[(ov.strategy == "global") & (ov.budget == k)].iloc[0]
re_ = ov[(ov.strategy == "regional") & (ov.budget == k)].iloc[0]

c1, c2, c3 = st.columns(3)
c1.metric("Tiếp cận được nhóm hài lòng thấp", pt(cur.overall_recall))
c2.metric("Chênh lệch tiếp cận giữa vùng", so(cur.region_recall_gap * 100, 1) + " điểm %")
c3.metric("Chênh lệch tỷ lệ được gặp", so(cur.region_selrate_gap * 100, 1) + " điểm %")

st.caption(
    "Chênh lệch là khoảng cách giữa vùng cao nhất và vùng thấp nhất. Số càng nhỏ thì "
    "các vùng càng đều nhau. Các tỷ lệ ở trang này tính có trọng số khảo sát, nên hơi "
    "khác tỷ lệ đếm theo đầu người ở trang Danh sách gặp."
)

support_warning(d)

tab1, tab2, tab3 = st.tabs(
    ["Từng vùng", "Đổi cách chia thì sao", "Gặp nhiều hơn thì được gì"]
)

with tab1:
    axis = st.selectbox(
        "Xem theo", ["region", "gender", "escs"],
        format_func={"region": "Vùng", "gender": "Giới tính",
                     "escs": "Hoàn cảnh gia đình"}.get,
    )
    g = d["metrics_group"]
    g = g[(g.strategy == strat) & (g.budget == k) & (g.axis == axis)].copy()
    namer = {"region": region_label, "gender": GENDER_NAME.get,
             "escs": ESCS_NAME.get}[axis]
    g["nhan"] = g.group.map(namer).fillna(g.group)

    cA, cB = st.columns([1.1, 1])
    with cA:
        st.dataframe(
            pd.DataFrame({
                "Nhóm": g.nhan,
                "Tiếp cận": g.weighted_recall.map(pt),
                "Được gặp": g.selection_rate.map(lambda v: pt(v, 1)),
                "Đủ cỡ mẫu": np.where(g.flag == "OK", "Có", "Không"),
            }),
            width="stretch", hide_index=True,
        )
    with cB:
        fig, ax = plt.subplots(figsize=(6.0, 3.8))
        x = np.arange(len(g))[::-1]
        ax.barh(x + 0.2, g.weighted_recall * 100, 0.4,
                label="Tiếp cận nhóm hài lòng thấp", color="#4472C4")
        ax.barh(x - 0.2, g.selection_rate * 100, 0.4,
                label="Học sinh được gặp", color="#9BBB59")
        ax.set_yticks(x)
        ax.set_yticklabels(g.nhan, fontsize=9)
        ax.set_xlabel("%")
        ax.legend(fontsize=8, frameon=False, loc="upper center",
                  bbox_to_anchor=(0.5, 1.14), ncol=2)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

    if axis == "region":
        ok = g[g.flag == "OK"]
        best = ok.loc[ok.weighted_recall.idxmax()]
        worst = ok.loc[ok.weighted_recall.idxmin()]
        st.info(
            f"{best.nhan} có tỷ lệ tiếp cận cao nhất ({pt(best.weighted_recall)}), "
            f"{worst.nhan} thấp nhất ({pt(worst.weighted_recall)}). Mỗi vùng chỉ có vài "
            f"chục đến hơn một trăm em hài lòng thấp trong mẫu, nên chưa thể coi đây là "
            f"thứ hạng chắc chắn giữa các vùng."
        )

with tab2:

    st.dataframe(
        pd.DataFrame({
            "": ["Tiếp cận được nhóm hài lòng thấp",
                 "Chênh lệch tiếp cận giữa vùng (điểm %)",
                 "Chênh lệch tỷ lệ được gặp (điểm %)"],
            STRATEGY_NAME["global"]: [pt(gl.overall_recall, 1),
                                      so(gl.region_recall_gap * 100, 1),
                                      so(gl.region_selrate_gap * 100, 1)],
            STRATEGY_NAME["regional"]: [pt(re_.overall_recall, 1),
                                        so(re_.region_recall_gap * 100, 1),
                                        so(re_.region_selrate_gap * 100, 1)],
        }),
        width="stretch", hide_index=True,
    )

    st.success(
        f"Khi chia theo số học sinh mỗi vùng, chênh lệch tỷ lệ được gặp giảm từ "
        f"{so(gl.region_selrate_gap * 100, 1)} còn {so(re_.region_selrate_gap * 100, 1)} "
        f"điểm phần trăm. Đổi lại, tỷ lệ tiếp cận nhóm hài lòng thấp giảm từ "
        f"{pt(gl.overall_recall, 1)} còn {pt(re_.overall_recall, 1)}."
    )

    st.warning(
        "Các vùng được gặp đều hơn chưa có nghĩa là kết quả đều hơn. Nghiên cứu chưa đủ "
        "bằng chứng để nói chênh lệch tiếp cận giữa các vùng thực sự giảm. Chọn cách "
        "chia nào là quyết định của người phụ trách.",
        icon="⚠️",
    )

    ci = d["tradeoff_ci"]
    MET_VI = {"overall_recall": "Tiếp cận được nhóm hài lòng thấp",
              "region_recall_gap": "Chênh lệch tiếp cận giữa vùng",
              "region_selrate_gap": "Chênh lệch tỷ lệ được gặp"}
    if ci is not None:
        row = ci[ci.budget.astype(str) == str(k)].copy()
        if not row.empty:
            with st.expander("Khoảng tin cậy 95% của các thay đổi trên"):
                st.dataframe(
                    pd.DataFrame({
                        "Chỉ số": row.metric.map(MET_VI).fillna(row.metric),
                        "Thay đổi (điểm %)": row.observed_diff.map(lambda v: so(v * 100, 1)),
                        "Từ": row.ci_lower.map(lambda v: so(v * 100, 1)),
                        "Đến": row.ci_upper.map(lambda v: so(v * 100, 1)),
                        "Đủ bằng chứng có thay đổi": np.where(row.ci_excludes_zero,
                                                          "Có", "Chưa đủ"),
                    }),
                    width="stretch", hide_index=True,
                )
                st.caption(
                    "Chưa đủ nghĩa là khoảng tin cậy có chứa số 0. Điều đó không "
                    "chứng minh là không có thay đổi."
                )

with tab3:
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for s, color, mk in [("global", "#C0504D", "o"), ("regional", "#4472C4", "s")]:
        sub = ov[ov.strategy == s].sort_values("budget")
        ax.plot(sub.budget * 100, sub.overall_recall * 100, marker=mk, color=color,
                label=STRATEGY_NAME[s], lw=1.8, ms=7)
    cur_pt = ov[(ov.strategy == strat) & (ov.budget == k)].iloc[0]
    ax.scatter([cur_pt.budget * 100], [cur_pt.overall_recall * 100], s=220,
               facecolors="none", edgecolors="#222", lw=1.8, zorder=5)
    ax.set_xlabel("Tỷ lệ học sinh được gặp (%)")
    ax.set_ylabel("Tiếp cận được nhóm\nhài lòng thấp (%)")
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(alpha=0.25, lw=0.6)
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)

    gl_all = ov[ov.strategy == "global"].sort_values("budget").reset_index(drop=True)
    first = (gl_all.overall_recall[1] - gl_all.overall_recall[0]) / 5 * 100
    last = (gl_all.overall_recall[3] - gl_all.overall_recall[2]) / 5 * 100
    st.success(
        f"Trong khoảng từ 5% đến 10%, gặp thêm 1% học sinh thì tiếp cận thêm khoảng "
        f"{so(first, 1)} điểm phần trăm nhóm hài lòng thấp. Trong khoảng từ 15% đến 20%, "
        f"con số này còn {so(last, 1)}. Khi tăng số lượt gặp, nên tính cả năng lực hỗ "
        f"trợ sau buổi gặp."
    )

disclaimer_bar()
