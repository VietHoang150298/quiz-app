import os
import pandas as pd
import streamlit as st

# ✅ Dùng relative path để deploy cloud
QUIZ_DIR = "quiz_sets"

def load_quiz(version):
    path = f"{QUIZ_DIR}/de_{version}.csv"
    return pd.read_csv(path, encoding="utf-8")

st.title("🎯 Ứng dụng làm bài trắc nghiệm")

# ✅ Lấy danh sách đề trong thư mục
available_versions = sorted([
    int(f.split("_")[1].split(".")[0])
    for f in os.listdir(QUIZ_DIR)
    if f.startswith("de_") and f.endswith(".csv")
])

selected_version = st.selectbox(
    "Chọn đề thi:",
    available_versions,
    format_func=lambda x: f"Đề số {x}"
)

# ✅ Load đề được chọn
df = load_quiz(selected_version)
num_questions = len(df)

st.write(f"### ✅ Bạn đang làm: Đề {selected_version}")

# ✅ Lưu đáp án người dùng
if "user_answers" not in st.session_state:
    st.session_state.user_answers = {}

# ✅ Hiển thị câu hỏi
for i, row in df.iterrows():
    st.markdown(f"#### Câu {i+1}: {row['question']}")

    options = {
        "A": row["A"],
        "B": row["B"],
        "C": row["C"],
        "D": row["D"]
    }

    choice = st.radio(
        f"Chọn đáp án cho câu {i+1}:",
        options.keys(),
        format_func=lambda x: f"{x}. {options[x]}",
        key=f"q_{i}"
    )

    st.session_state.user_answers[i] = choice

# ✅ Nộp bài
if st.button("Nộp bài"):

    # ---------------------------------------------------------------
    # ✅ 1) TÍNH ĐIỂM VÀ HIỂN THỊ NGAY
    # ---------------------------------------------------------------
    correct = 0
    for i in range(num_questions):
        if st.session_state.user_answers.get(i) == df.loc[i, "answer"]:
            correct += 1

    st.subheader(f"🎉 **Điểm của bạn: {correct}/{num_questions}**")
    st.write("---")

    # ---------------------------------------------------------------
    # ✅ 2) HIỂN THỊ CHI TIẾT TỪNG CÂU
    # ---------------------------------------------------------------
    st.subheader("✅ KẾT QUẢ CHI TIẾT")

    for i in range(num_questions):

        st.write(f"### Câu {i+1}: {df.loc[i, 'question']}")

        user_ans = st.session_state.user_answers.get(i, "Không chọn")
        correct_ans = df.loc[i, "answer"]

        options = {
            "A": df.loc[i, "A"],
            "B": df.loc[i, "B"],
            "C": df.loc[i, "C"],
            "D": df.loc[i, "D"],
        }

        # ✅ Hiển thị A/B/C/D với highlight
        for opt_key, opt_text in options.items():

            if opt_key == correct_ans:
                st.markdown(f"✅ **{opt_key}. {opt_text}** (Đáp án đúng)")

            elif opt_key == user_ans:
                st.markdown(f"❌ **{opt_key}. {opt_text}** (Bạn chọn sai)")

            else:
                st.markdown(f"- {opt_key}. {opt_text}")

        st.write("---")
