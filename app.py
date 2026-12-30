import math
import re
from collections import Counter

import ollama
import streamlit as st
from pypdf import PdfReader

MODEL = "llama3.2"


def read_chunks(pdf_file, size=800, overlap=150):
    """Step 1: read the PDF and cut each page into small overlapping pieces."""
    chunks = []
    for page_number, page in enumerate(PdfReader(pdf_file).pages, start=1):
        text = page.extract_text() or ""
        for start in range(0, len(text), size - overlap):
            piece = text[start:start + size].strip()
            if piece:
                chunks.append((page_number, piece))
    return chunks


def words(text):
    return re.findall(r"\w+", text.lower())


def find_relevant(question, chunks, top=4):
    """Step 2: pick the pieces whose words best match the question."""
    counts = [Counter(words(text)) for _, text in chunks]
    scores = [0.0] * len(chunks)
    for word in set(words(question)):
        found_in = sum(1 for count in counts if word in count)
        if found_in == 0:
            continue
        # Rare words matter more than common words like "the"
        weight = math.log(1 + len(chunks) / found_in)
        for i, count in enumerate(counts):
            if word in count:
                scores[i] += weight * (1 + math.log(count[word]))
    best = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:top]
    return [chunks[i] for i in best]


def ask_ai(question, pieces):
    """Step 3: give those pieces to the AI model and ask it to answer."""
    context = "\n\n".join(f"(Page {page}) {text}" for page, text in pieces)
    prompt = (
        "Answer the question using only the text below. "
        "Mention the page number. If the answer is not there, say you don't know.\n\n"
        f"TEXT:\n{context}\n\nQUESTION: {question}"
    )
    reply = ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}])
    return reply["message"]["content"]


def main():
    st.title("Chat with your PDF")
    pdf_file = st.file_uploader("Upload a PDF", type="pdf")
    if not pdf_file:
        st.stop()

    chunks = read_chunks(pdf_file)
    if not chunks:
        st.error("No text found. This PDF may be a scanned image.")
        st.stop()

    question = st.chat_input("Ask something about the PDF")
    if question:
        st.chat_message("user").write(question)
        pieces = find_relevant(question, chunks)
        with st.chat_message("assistant"):
            try:
                with st.spinner("Thinking..."):
                    st.write(ask_ai(question, pieces))
            except Exception as error:
                st.error(f"Could not reach the AI model. Is Ollama running? ({error})")
            with st.expander("Text used for this answer"):
                for page, text in pieces:
                    st.markdown(f"**Page {page}**")
                    st.text(text)


if __name__ == "__main__":
    main()
    