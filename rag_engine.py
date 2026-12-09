
import os
import json
import pymupdf
def get_response_text(response):
    content = response.content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "\n".join(
            item.get("text", "")
            for item in content
            if isinstance(item, dict) and item.get("type") == "text"
        )

    return str(content)

from dotenv import load_dotenv
from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_chroma import Chroma

# Load API key from .env
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("Google API key not found. Check your .env file.")

# Initialize Gemini embeddings
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=GOOGLE_API_KEY
)

# Initialize Gemini LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-flash-latest",
    google_api_key=GOOGLE_API_KEY,
    temperature=0.3
)


def extract_text_from_pdf(pdf_file):
    """Extract text and page numbers from an uploaded PDF."""

    pdf_document = pymupdf.open(
    stream=pdf_file.getvalue(),
    filetype="pdf"
)

    documents = []

    for page_number, page in enumerate(pdf_document, start=1):
        page_text = page.get_text()

        if page_text.strip():
            documents.append(
                Document(
                    page_content=page_text,
                    metadata={"page": page_number}
                )
            )

    pdf_document.close()

    if not documents:
        raise ValueError(
            "No readable text found. Please upload a text-based PDF."
        )

    return documents


def create_vector_store(pdf_file):
    """Split PDF text and store embeddings in ChromaDB."""

    documents = extract_text_from_pdf(pdf_file)

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = text_splitter.split_documents(documents)

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name="study_assistant"
    )

    return vector_store, len(chunks)


def ask_question(vector_store, question):
    """Retrieve relevant PDF chunks and answer using Gemini."""

    relevant_docs = vector_store.similarity_search(
        question,
        k=4
    )

    context = "\n\n".join(
        [
            f"Page {doc.metadata.get('page', 'Unknown')}:\n"
            f"{doc.page_content}"
            for doc in relevant_docs
        ]
    )

    prompt = f"""
    You are an intelligent study assistant.

    Answer the student's question using ONLY the
    information in the provided PDF context.

    If the answer is not available in the context,
    clearly say that the information is not available
    in the uploaded PDF.

    Explain in simple English.

    PDF CONTEXT:
    {context}

    STUDENT QUESTION:
    {question}

    ANSWER:
    """

    response = llm.invoke(prompt)

    sources = sorted(
        {
            doc.metadata.get("page")
            for doc in relevant_docs
            if doc.metadata.get("page") is not None
        }
    )

    return get_response_text(response), sources


def generate_notes(vector_store):
    """Generate short study notes from retrieved PDF content."""

    docs = vector_store.similarity_search(
        "Important topics, definitions, concepts and key points",
        k=8
    )

    context = "\n\n".join(
        doc.page_content for doc in docs
    )

    prompt = f"""
    Create short and useful study notes from the
    following PDF content.

    Include:
    1. Important headings
    2. Simple definitions
    3. Key points
    4. Important concepts

    Use simple English and clear bullet points.

    PDF CONTENT:
    {context}
    """

    response = llm.invoke(prompt)

    return get_response_text(response)


def generate_quiz(vector_store, num_questions=5):
    """Generate MCQ questions using uploaded PDF content."""

    docs = vector_store.similarity_search(
        "Important concepts, definitions and topics for quiz questions",
        k=8
    )

    context = "\n\n".join(
        doc.page_content for doc in docs
    )

    prompt = f"""
    Create exactly {num_questions} multiple-choice questions
    using ONLY the following PDF content.

    Return ONLY a valid JSON list.
    Do not include markdown or extra text.

    Each question must follow this format:
    {{
        "question": "Question text",
        "options": [
            "Option A",
            "Option B",
            "Option C",
            "Option D"
        ],
        "answer_index": 0,
        "explanation": "Short explanation"
    }}

    answer_index must be a number from 0 to 3.
    Make sure there are exactly four options.

    PDF CONTENT:
    {context}
    """

    response = llm.invoke(prompt)

    response_text = get_response_text(response).strip()

    # Remove markdown code fences if present
    if response_text.startswith("```"):
        response_text = response_text.replace("```json", "")
        response_text = response_text.replace("```", "").strip()

    quiz = json.loads(response_text)

    if not isinstance(quiz, list) or len(quiz) != num_questions:
        raise ValueError("AI did not generate the expected number of questions.")

    for item in quiz:
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("question"), str)
            or not isinstance(item.get("options"), list)
            or len(item["options"]) != 4
            or not isinstance(item.get("answer_index"), int)
            or item["answer_index"] not in range(4)
            or not isinstance(item.get("explanation"), str)
        ):
            raise ValueError("The generated quiz format is invalid.")

    return quiz

