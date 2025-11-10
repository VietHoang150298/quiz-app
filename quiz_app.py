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

# ===== HIỂN THỊ CÂU HỎI =====
for i, row in df.iterrows():
    # ----- Bôi đậm + đỏ Q_keyword trong câu hỏi -----
    question_text = row['question']
    q_keyword = str(row.get('Q_keyword', '')).strip()
    if q_keyword:
        question_text_display = question_text.replace(
            q_keyword,
            f"<span style='color:red; font-weight:bold'>{q_keyword}</span>"
        )
    else:
        question_text_display = question_text

    st.markdown(f"#### Câu {i+1}: {question_text_display}", unsafe_allow_html=True)

    # ----- Chuẩn bị các lựa chọn và highlight A_keyword -----
    a_keyword = str(row.get('A_keyword', '')).strip()
    options = {
        "A": row["A"],
        "B": row["B"],
        "C": row["C"],
        "D": row["D"]
    }

    # Highlight keyword trong các option bằng **bold**
    options_display = {}
    for opt_key, opt_text in options.items():
        if a_keyword and a_keyword in opt_text:
            opt_text_display = opt_text.replace(a_keyword, f"**{a_keyword}**")
        else:
            opt_text_display = opt_text
        options_display[opt_key] = opt_text_display

    choice = st.radio(
        f"Chọn đáp án cho câu {i+1}:",
        options.keys(),
        format_func=lambda x: f"{x}. {options_display[x]}",
        key=f"q_{i}"
    )

    st.session_state.user_answers[i] = choice

# ===== NỘP BÀI =====
if st.button("Nộp bài"):

    # 1) TÍNH ĐIỂM
    correct = 0
    for i in range(num_questions):
        if st.session_state.user_answers.get(i) == df.loc[i, "answer"]:
            correct += 1

    st.subheader(f"🎉 **Điểm của bạn: {correct}/{num_questions}**")
    st.write("---")

    # 2) HIỂN THỊ KẾT QUẢ CHI TIẾT
    st.subheader("✅ KẾT QUẢ CHI TIẾT")

    for i in range(num_questions):
        # ----- Bôi đậm + đỏ Q_keyword trong câu hỏi -----
        question_text = df.loc[i, 'question']
        q_keyword = str(df.loc[i].get('Q_keyword', '')).strip()
        if q_keyword:
            question_text_display = question_text.replace(
                q_keyword,
                f"<span style='color:red; font-weight:bold'>{q_keyword}</span>"
            )
        else:
            question_text_display = question_text

        st.markdown(f"### Câu {i+1}: {question_text_display}", unsafe_allow_html=True)

        user_ans = st.session_state.user_answers.get(i, "Không chọn")
        correct_ans = df.loc[i, "answer"]

        # ----- Bôi đậm A_keyword trong đáp án -----
        a_keyword = str(df.loc[i].get('A_keyword', '')).strip()
        options = {
            "A": df.loc[i, "A"],
            "B": df.loc[i, "B"],
            "C": df.loc[i, "C"],
            "D": df.loc[i, "D"],
        }

        for opt_key, opt_text in options.items():
            if a_keyword and a_keyword in opt_text:
                opt_text_display = opt_text.replace(a_keyword, f"**{a_keyword}**")
            else:
                opt_text_display = opt_text

            # Hiển thị đáp án
            if opt_key == correct_ans:
                st.markdown(f"✅ **{opt_key}. {opt_text_display}** (Đáp án đúng)")
            elif opt_key == user_ans:
                st.markdown(f"❌ **{opt_key}. {opt_text_display}** (Bạn chọn sai)")
            else:
                st.markdown(f"- {opt_key}. {opt_text_display}")

        st.write("---")
