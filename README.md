# 📚 AI-Powered Study Assistant using LLM and RAG

An intelligent study assistant that helps students learn smarter by uploading PDF study materials and interacting with them using Generative AI and Retrieval-Augmented Generation (RAG).

## 🚀 Features

- **PDF Upload:** Upload study materials in PDF format.
- **PDF Processing:** Extract text and split it into smaller chunks.
- **Ask Questions:** Ask questions and receive answers based on the uploaded PDF.
- **Source References:** Display source page numbers for generated answers.
- **Generate Short Notes:** Create simple, structured study notes.
- **Download Notes:** Download generated notes as a TXT file.
- **MCQ Quiz:** Generate five multiple-choice questions from the uploaded PDF.
- **Quiz Evaluation:** Calculate scores, percentages, display correct answers and explanations.

## 🛠️ Technologies Used

- Python
- Streamlit
- Google Gemini AI
- LangChain
- Retrieval-Augmented Generation (RAG)
- ChromaDB
- PyMuPDF
- Python-dotenv

## 📂 Project Structure

```text
AI-Study-Assistant/
│
├── app.py
├── rag_engine.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/maraka-jahnavi/AI-Powered-Study-Assistant.git
```

### 2. Open the Project Folder

```bash
cd AI-Study-Assistant
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Gemini API Key

Create a `.env` file in the project root directory and add:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Get your API key from Google AI Studio.

**Important:** Never upload your `.env` file or expose your API key on GitHub.

### 7. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 💡 How It Works

1. Upload a PDF study document.
2. Extract text using PyMuPDF.
3. Split the extracted text into smaller chunks.
4. Convert text chunks into embeddings.
5. Store embeddings in ChromaDB.
6. Retrieve relevant chunks when a question is asked.
7. Generate answers using Google Gemini AI.
8. Generate short notes and MCQ quizzes from the document.

## 🎯 Project Objective

The main objective is to make learning easier and more interactive by combining Large Language Models (LLMs) with Retrieval-Augmented Generation (RAG).

## 👩‍💻 Developed By

**M. Jahnavi**

B.Tech – Computer Science and Engineering
