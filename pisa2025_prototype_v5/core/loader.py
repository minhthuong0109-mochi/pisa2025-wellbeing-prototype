# -*- coding: utf-8 -*-
"""Đọc bundle đã khoá. Prototype KHÔNG huấn luyện và KHÔNG tính lại mô hình:
số liệu trên màn hình đọc từ bộ dữ liệu do notebook 21 sinh ra."""
from pathlib import Path
import json
import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parent.parent / "data"

REGION_NAME = {
    "70401": "Đồng bằng sông Cửu Long",
    "70402": "Miền Trung và Tây Nguyên",
    "70403": "Trung du và miền núi phía Bắc",
    "70404": "Đồng bằng sông Hồng",
    "70405": "Đông Nam Bộ",
}

FEATURE_NAME = {
    "BULLIED": "Bị bắt nạt",
    "FAMSUP": "Hỗ trợ từ gia đình",
    "FEELSAFE": "Cảm giác an toàn ở trường",
    "TEACHSUP": "Hỗ trợ của giáo viên trong lớp khoa học",
    "ESCS": "Hoàn cảnh kinh tế gia đình",
    "HOMEPOS": "Tài sản gia đình",
    "HISCED": "Học vấn cha mẹ",
    "AGE": "Tuổi",
    "ST004D01T (nam)": "Giới tính",
}

STRATEGY_NAME = {
    "global": "Chọn theo điểm, không phân biệt vùng",
    "regional": "Chia suất theo tỷ lệ học sinh mỗi vùng",
}

ESCS_NAME = {
    "Q1": "Khó khăn nhất (20%)",
    "Q2": "Khó khăn",
    "Q3": "Trung bình",
    "Q4": "Thuận lợi",
    "Q5": "Thuận lợi nhất (20%)",
    "ESCS_MISSING": "Không có thông tin",
}

GENDER_NAME = {"Female": "Nữ", "Male": "Nam"}

# Các chỉ số của PISA được chuẩn hoá quanh trung bình 0, nên con số thô không
# nói lên điều gì với người đọc. Quy về năm mức để đọc được ngay.
SCALED = {"BULLIED", "FEELSAFE", "TEACHSUP", "FAMSUP", "ESCS", "HOMEPOS"}
BANDS = [(1.0, "rất cao"), (0.5, "cao"), (-0.5, "trung bình"),
         (-1.0, "thấp"), (-99.0, "rất thấp")]


def so(x, nd=0):
    """Viết số theo kiểu Việt Nam: 7.217 và 5,1."""
    return f"{x:,.{nd}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def pt(x, nd=0):
    return so(x * 100, nd) + "%"


def value_text(feature, value, missing=False):
    """Đổi giá trị thô thành chữ đọc được."""
    if missing:
        return "không có số liệu"
    if feature in SCALED:
        for cut, word in BANDS:
            if value >= cut:
                return word
        return "rất thấp"
    if feature == "AGE":
        return f"{value:.1f}".replace(".", ",")
    if feature == "HISCED":
        return f"mức {int(round(value))} trên thang 1–9"
    if feature.startswith("ST004D01T"):
        return "Nữ" if round(value) == 1 else "Nam"  # codebook PISA: 1 = nữ, 2 = nam
    return f"{value:,.2f}"


@st.cache_data(show_spinner=False)
def load():
    """Trả về toàn bộ bundle. Cache để mỗi lần đổi ngân sách không đọc lại đĩa."""
    d = {}
    for name in ["students", "ranks", "selection", "shap_local", "base_pred"]:
        d[name] = pd.read_parquet(DATA / f"{name}.parquet")
    for name in ["shap_global", "metrics_group", "metrics_overall", "support"]:
        d[name] = pd.read_csv(DATA / f"{name}.csv")
    d["meta"] = json.loads((DATA / "meta.json").read_text(encoding="utf-8"))

    # Thứ hạng chung lấy theo Bảng 4.5 của luận văn (14_shap_global_importance.csv).
    d["shap_global"] = pd.read_csv(Path(__file__).resolve().parent / "shap_global_bang_4_5.csv")

    ci_path = DATA / "tradeoff_ci.csv"
    d["tradeoff_ci"] = pd.read_csv(ci_path) if ci_path.exists() else None
    return d


def region_label(code):
    return REGION_NAME.get(str(code), str(code))


def feature_label(name):
    return FEATURE_NAME.get(name, name)


def unstable_groups(support):
    """Các nhóm không đạt ngưỡng support đã ấn định trước (≥30 ca dương, ≥10 trường)."""
    return support[support.flag == "FLAG_UNSTABLE"]
