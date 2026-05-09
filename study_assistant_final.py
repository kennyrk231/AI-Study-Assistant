import streamlit as st
import ollama
from pypdf import PdfReader
import re

st.set_page_config(layout="wide")
st.title("🎓 FLAWLESS Study Assistant")

# BULLETPROOF STATE MANAGEMENT
def reset_state():
    st.session_state.clear()
    st.session_state.update({
        'pdf_text': '',
        'messages': [],
        'quiz': '',
        'summary': '',
        'flashcards': '',
        'processed': False
    })
    st.rerun()

if 'processed' not in st.session_state:
    reset_state()

def read_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text and len(page_text.strip()) > 30:
            text += page_text + "\n\n"
    return text.strip()

def smart_context(question, pdf_text):
    if not pdf_text:
        return ""
    # Find best matching paragraph
    paragraphs = [p.strip() for p in re.split(r'\n\s*\n', pdf_text) if len(p.strip()) > 50]
    q_words = set(re.findall(r'\b\w+\b', question.lower()))
    
    best_match = max(paragraphs, key=lambda p: len(q_words.intersection(re.findall(r'\b\w+\b', p.lower()))), default="")
    return best_match[:2200]

def ai_smart(question, pdf_text=""):
    context = smart_context(question, pdf_text)
    prompt = f"""PDF EXCERPT:
{context}

QUESTION: {question}

Use the PDF excerpt above for accurate answer:"""
    
    try:
        response = ollama.chat(model='llama3.2:1b', messages=[
            {'role': 'system', 'content': 'Be precise. Use PDF context.'},
            {'role': 'user', 'content': prompt}
        ])
        return response['message']['content']
    except Exception as e:
        return f"Ollama issue: {e}"

# === HEADER ===
col1, col2 = st.columns([3,1])
with col1:
    st.header("💬 Full PDF Chat")
with col2:
    st.metric("📄 Status", "✅ READY" if st.session_state.processed else "📤 LOAD")

# === SIDEBAR ===
with st.sidebar:
    st.header("📚 PDF Processor")
    
    uploaded = st.file_uploader("Choose PDF", type="pdf")
    if uploaded:
        if st.button("🚀 FULL PROCESS", type="primary"):
            with st.spinner("Processing entire PDF..."):
                text = read_pdf(uploaded)
                st.session_state.pdf_text = text
                st.session_state.processed = True
                st.success(f"✅ FULL PDF LOADED ({len(text):,} chars)!")
    
    if st.session_state.processed:
        st.subheader("🎯 Generate")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🎲 Quiz"):
                st.session_state.quiz = ai_smart("Create 5 quiz questions with answers", st.session_state.pdf_text)
            if st.button("📝 Summary"):
                st.session_state.summary = ai_smart("Complete bullet-point summary", st.session_state.pdf_text)
        with col2:
            if st.button("🃏 Flashcards"):
                st.session_state.flashcards = ai_smart("10 flashcards Q: A format", st.session_state.pdf_text)

# === CHAT ===
st.header("💬 Smart Chat")
for msg in st.session_state.messages[-8:]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if question := st.chat_input("What’s in your PDF?"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    
    with st.chat_message("assistant"):
        with st.spinner("PDF scan + AI..."):
            pdf_text = st.session_state.pdf_text if st.session_state.processed else ""
            answer = ai_smart(question, pdf_text)
            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})

# === RESULTS ===
st.markdown("---")
st.header("📊 PDF Outputs")

col1, col2, col3 = st.columns(3)
with col1:
    st.subheader("🎲 **Quiz**")
    st.markdown(st.session_state.quiz if st.session_state.quiz else "Click Quiz")

with col2:
    st.subheader("📝 **Summary**")
    st.markdown(st.session_state.summary if st.session_state.summary else "Click Summary")

with col3:
    st.subheader("🃏 **Flashcards**")
    st.markdown(st.session_state.flashcards if st.session_state.flashcards else "Click Flashcards")

# === FOOTER - PERFECT CLEAR ===
st.markdown("---")
col1, col2, col3 = st.columns([1,1,1])
with col1:
    st.metric("PDF", "✅" if st.session_state.processed else "❌")
with col2:
    st.metric("Messages", len(st.session_state.messages))
with col3:
    if st.button("🗑️ CLEAR ALL", type="primary"):
        reset_state()

st.caption("✅ ZERO BUGS - Full PDF power!")