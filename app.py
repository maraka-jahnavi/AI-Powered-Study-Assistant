
import streamlit as st

from rag_engine import (
    create_vector_store,
    ask_question,
    generate_notes,
    generate_quiz
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Study Assistant",
    page_icon="📚",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #f5f7fb;
}

.main-title {
    font-size: 36px;
    font-weight: 800;
    color: #243b67;
    text-align: center;
    margin-bottom: 5px;
}

.sub-title {
    font-size: 16px;
    color: #64748b;
    text-align: center;
    margin-bottom: 25px;
}

div.stButton > button {
    background-color: #3157c8;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 18px;
    font-weight: 600;
}

div.stButton > button:hover {
    background-color: #243b9b;
    color: white;
}

div[data-testid="stMetric"] {
    background-color: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE INITIALIZATION
# --------------------------------------------------

if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

if "file_name" not in st.session_state:
    st.session_state.file_name = None

if "chunk_count" not in st.session_state:
    st.session_state.chunk_count = 0

if "quiz" not in st.session_state:
    st.session_state.quiz = None

if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False

if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}

if "quiz_score" not in st.session_state:
    st.session_state.quiz_score = 0

if "notes" not in st.session_state:
    st.session_state.notes = None


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">📚 AI-Powered Study Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Your Personal AI Learning Companion</div>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("📚 Study Assistant")

    st.write("Learn smarter with AI!")

    st.divider()

    st.subheader("📄 Study Material")

    if st.session_state.file_name:

        st.success("PDF Processed")

        st.write(
            f"**File:** {st.session_state.file_name}"
        )

        st.write(
            f"**Text Chunks:** {st.session_state.chunk_count}"
        )

    else:
        st.info("No PDF uploaded yet.")

    st.divider()

    st.subheader("✨ Available Features")

    st.write("💬 Ask Questions")
    st.write("📝 Generate Short Notes")
    st.write("📋 MCQ Quiz")

    st.divider()

    st.caption("AI-Powered Study Assistant | Python + RAG")


# --------------------------------------------------
# PDF UPLOAD AND PROCESSING
# --------------------------------------------------

st.header("📄 Upload Study Material")

uploaded_file = st.file_uploader(
    "Choose your study PDF",
    type=["pdf"],
    help="Upload a text-based PDF to get started."
)

if uploaded_file is not None:

    if (
        st.session_state.file_name is not None
        and uploaded_file.name != st.session_state.file_name
    ):
        st.warning(
            "You selected a new PDF. Click Process PDF to use it."
        )

    if st.button("⚡ Process PDF", use_container_width=True):

        with st.spinner(
            "Reading PDF and creating knowledge base..."
        ):

            try:

                vector_store, chunk_count = create_vector_store(
                    uploaded_file
                )

                st.session_state.vector_store = vector_store
                st.session_state.file_name = uploaded_file.name
                st.session_state.chunk_count = chunk_count

                # Reset previous quiz and notes
                st.session_state.quiz = None
                st.session_state.quiz_submitted = False
                st.session_state.quiz_answers = {}
                st.session_state.quiz_score = 0
                st.session_state.notes = None

                for i in range(20):
                    st.session_state.pop(f"question_{i}", None)

                st.success("PDF processed successfully!")

                st.info(
                    f"Created {chunk_count} text chunks."
                )

            except Exception as e:

                st.error(f"Error processing PDF: {e}")


# --------------------------------------------------
# FEATURES
# --------------------------------------------------

if st.session_state.vector_store is not None:

    st.divider()

    st.header("🚀 Learning Dashboard")

    tab1, tab2, tab3 = st.tabs([
        "💬 Ask Questions",
        "📝 Short Notes",
        "📋 MCQ Quiz"
    ])


    # --------------------------------------------------
    # TAB 1: ASK QUESTIONS
    # --------------------------------------------------

    with tab1:

        st.subheader("💬 Ask Anything About Your PDF")

        st.write(
            "Enter a question and get an AI-generated answer "
            "based on your uploaded study material."
        )

        question = st.text_input(
            "Your Question",
            placeholder="Example: What are the important concepts?"
        )

        if st.button("🔍 Get Answer"):

            if question.strip():

                with st.spinner("Finding the answer..."):

                    try:

                        answer, sources = ask_question(
                            st.session_state.vector_store,
                            question
                        )

                        st.markdown("### 💡 Answer")

                        st.markdown(answer)

                        if sources:

                            st.caption(
                                "📄 Source Pages: "
                                + ", ".join(map(str, sources))
                            )

                    except Exception as e:

                        st.error(f"Error getting answer: {e}")

            else:

                st.warning("Please enter a question.")


    # --------------------------------------------------
    # TAB 2: GENERATE SHORT NOTES
    # --------------------------------------------------

    with tab2:

        st.subheader("📝 Generate Short Notes")

        st.write(
            "Create easy-to-understand study notes "
            "from your uploaded PDF."
        )

        if st.button("✨ Generate Notes"):

            with st.spinner("Generating your study notes..."):

                try:

                    notes = generate_notes(
                        st.session_state.vector_store
                    )

                    st.session_state.notes = notes

                except Exception as e:

                    st.error(f"Error generating notes: {e}")

        if st.session_state.notes:

            st.markdown("### 📖 Your Study Notes")

            st.markdown(st.session_state.notes)

            st.download_button(
                label="⬇️ Download Notes",
                data=st.session_state.notes,
                file_name="AI_Study_Notes.txt",
                mime="text/plain"
            )


    # --------------------------------------------------
    # TAB 3: MCQ QUIZ
    # --------------------------------------------------

    with tab3:

        st.subheader("📋 Test Your Knowledge")

        st.write(
            "Generate five multiple-choice questions "
            "from your uploaded PDF."
        )

        if st.button("🎯 Generate Quiz"):

            with st.spinner("Generating your MCQ quiz..."):

                try:

                    quiz = generate_quiz(
                        st.session_state.vector_store,
                        num_questions=5
                    )

                    st.session_state.quiz = quiz
                    st.session_state.quiz_submitted = False
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_score = 0

                    for i in range(20):
                        st.session_state.pop(f"question_{i}", None)

                except Exception as e:

                    st.error(f"Error generating quiz: {e}")


        # DISPLAY QUIZ

        if st.session_state.quiz is not None:

            st.markdown("### 🧠 Your MCQ Quiz")

            total_questions = len(st.session_state.quiz)

            for i, item in enumerate(st.session_state.quiz):

                st.markdown(
                    f"**Q{i + 1}. {item['question']}**"
                )

                answer = st.radio(
                    "Choose your answer:",
                    item["options"],
                    index=None,
                    key=f"question_{i}",
                    disabled=st.session_state.quiz_submitted
                )

                st.session_state.quiz_answers[i] = answer

                st.divider()


            # SUBMIT QUIZ

            if not st.session_state.quiz_submitted:

                if st.button("✅ Submit Quiz"):

                    score = 0

                    for i, item in enumerate(
                        st.session_state.quiz
                    ):

                        selected = st.session_state.quiz_answers.get(i)

                        correct_answer = item["options"][
                            item["answer_index"]
                        ]

                        if selected == correct_answer:
                            score += 1

                    st.session_state.quiz_score = score
                    st.session_state.quiz_submitted = True

                    st.rerun()


            # DISPLAY RESULT

            if st.session_state.quiz_submitted:

                score = st.session_state.quiz_score

                percentage = (score / total_questions) * 100

                st.markdown("### 🏆 Quiz Results")

                col1, col2 = st.columns(2)

                with col1:

                    st.metric(
                        "Your Score",
                        f"{score}/{total_questions}"
                    )

                with col2:

                    st.metric(
                        "Percentage",
                        f"{percentage:.0f}%"
                    )

                st.progress(percentage / 100)

                if score == total_questions:

                    st.success("Excellent! All answers are correct! 🎉")

                elif percentage >= 60:

                    st.success("Good job! Keep practicing! 👏")

                else:

                    st.info("Keep learning. You can improve! 💪")


                st.divider()

                st.markdown("### 📖 Answer Review")

                for i, item in enumerate(st.session_state.quiz):

                    correct_answer = item["options"][
                        item["answer_index"]
                    ]

                    selected = st.session_state.quiz_answers.get(i)

                    st.markdown(
                        f"**Q{i + 1}. {item['question']}**"
                    )

                    st.write(
                        f"Your Answer: {selected or 'Not answered'}"
                    )

                    st.write(
                        f"Correct Answer: {correct_answer}"
                    )

                    if selected == correct_answer:

                        st.success("Correct Answer! ✅")

                    else:

                        st.error("Incorrect Answer! ❌")

                    st.info(
                        f"Explanation: {item['explanation']}"
                    )


                # GENERATE NEW QUIZ

                if st.button("🔄 Generate New Quiz"):

                    st.session_state.quiz = None
                    st.session_state.quiz_submitted = False
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_score = 0

                    for i in range(20):
                        st.session_state.pop(f"question_{i}", None)

                    st.rerun()


else:

    st.info(
        "👆 Please upload and process a PDF to get started."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    "<center>Built with ❤️ using Python, Streamlit, "
    "Gemini AI and RAG</center>",
    unsafe_allow_html=True
)
