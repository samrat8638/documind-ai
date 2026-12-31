
import streamlit as st
import sys
import asyncio
from pathlib import Path
from collections import Counter

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

sys.path.append(str(ROOT_DIR))

from rag.vector_store import collection
from rag.pipeline import process_document
from rag.generation import ask_document
from mcp_server.gemini_mcp_client import run_mcp_assistant


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #0B1020;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #273449;
}

[data-testid="stSidebar"] h1 {
    color: #A78BFA;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #F8FAFC;
    margin-bottom: 4px;
}

.subtitle {
    color: #94A3B8;
    font-size: 14px;
    margin-bottom: 25px;
}

.section-title {
    color: #F1F5F9;
    font-size: 23px;
    font-weight: 700;
    margin-top: 15px;
}

.metric-card {
    background: linear-gradient(135deg, #182238, #111827);
    border: 1px solid #334155;
    border-radius: 14px;
    padding: 22px;
    min-height: 125px;
}

.metric-label {
    color: #94A3B8;
    font-size: 13px;
}

.metric-value {
    color: #F8FAFC;
    font-size: 30px;
    font-weight: 800;
    margin-top: 8px;
}

.info-card {
    background: #151F32;
    border: 1px solid #334155;
    padding: 18px;
    border-radius: 13px;
    margin-bottom: 12px;
}

[data-testid="stMetric"] {
    background: #151F32;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 15px;
}

.stButton > button {
    background: linear-gradient(90deg, #7C3AED, #6366F1);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
    min-height: 42px;
}

.stButton > button:hover {
    border: 1px solid #A78BFA;
    color: white;
    background: #6D28D9;
}

.stTextInput input, .stTextArea textarea {
    background: #151F32;
    color: #F8FAFC;
    border: 1px solid #334155;
    border-radius: 9px;
}

[data-testid="stFileUploader"] {
    background: #151F32;
    border: 1px dashed #7C3AED;
    border-radius: 13px;
    padding: 15px;
}

hr {
    border-color: #334155;
}

.footer {
    text-align: center;
    color: #64748B;
    font-size: 12px;
    padding: 25px 0;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def get_documents():

    stored_data = collection.get(include=["metadatas"])
    metadatas = stored_data.get("metadatas") or []

    return Counter(
        metadata["file_name"]
        for metadata in metadatas
        if metadata and "file_name" in metadata
    )


def get_excel_files():

    files = list(DATA_DIR.glob("*.xlsx"))
    files += list(DATA_DIR.glob("*.xls"))

    return sorted(files)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 📚 DocuMind AI")
    st.caption("INTELLIGENT DOCUMENT WORKSPACE")

    st.divider()

    page = st.radio(
        "WORKSPACE",
        [
            "Dashboard",
            "Upload Documents",
            "AI Assistant",
            "MCP Tools",
            "My Documents"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.markdown("### AI ENGINE")

    st.markdown("""
    <div class="info-card">
        <b>Gemini AI</b><br>
        <small style="color:#94A3B8;">Language model</small>
        <br><br>
        <b>ChromaDB</b><br>
        <small style="color:#94A3B8;">Vector database</small>
        <br><br>
        <b>MCP</b><br>
        <small style="color:#94A3B8;">Tool integration</small>
    </div>
    """, unsafe_allow_html=True)

    st.caption("DocuMind AI · 2026")


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    document_counts = get_documents()
    total_chunks = sum(document_counts.values())

    st.markdown(
        '<div class="main-title">Welcome to DocuMind AI 👋</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Your intelligent document analysis workspace.</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Indexed Documents", len(document_counts))

    with col2:
        st.metric("Total Chunks", total_chunks)

    with col3:
        st.metric("Excel Files", len(get_excel_files()))

    st.divider()

    st.markdown('<div class="section-title">Quick Actions</div>',
                unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="info-card">
            <h3>📤 Upload</h3>
            <p style="color:#94A3B8;">Upload and index your documents.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Upload Documents", key="dash_upload"):
            st.session_state["navigation"] = "Upload Documents"
            st.rerun()

    with c2:
        st.markdown("""
        <div class="info-card">
            <h3>🤖 AI Assistant</h3>
            <p style="color:#94A3B8;">Ask questions using RAG and Gemini.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Open AI Assistant", key="dash_ai"):
            st.session_state["navigation"] = "AI Assistant"
            st.rerun()

    with c3:
        st.markdown("""
        <div class="info-card">
            <h3>📊 MCP Tools</h3>
            <p style="color:#94A3B8;">Analyse Excel data with AI tools.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Open MCP Tools", key="dash_mcp"):
            st.session_state["navigation"] = "MCP Tools"
            st.rerun()

    st.markdown('<div class="section-title">Recent Documents</div>',
                unsafe_allow_html=True)

    if document_counts:
        for file_name, chunks in list(document_counts.items())[:5]:
            st.markdown(f"""
            <div class="info-card">
                📄 <b>{file_name}</b>
                <span style="float:right;color:#A78BFA;">
                    {chunks} chunks
                </span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No documents indexed yet. Upload your first document.")


# --------------------------------------------------
# UPLOAD DOCUMENTS
# --------------------------------------------------

elif page == "Upload Documents":

    st.markdown('<div class="main-title">📤 Upload Documents</div>',
                unsafe_allow_html=True)

    st.markdown(
        '<div class="subtitle">Upload your files and build your searchable knowledge base.</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="info-card">
        <h3>Supported Formats</h3>
        <p style="color:#94A3B8;">
        PDF · Excel · CSV · Word · TXT
        </p>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Choose your document",
        type=["pdf", "xlsx", "xls", "csv", "docx", "txt"]
    )

    if uploaded_file:

        st.success(f"Selected: {uploaded_file.name}")

        if st.button("🚀 Process Document", use_container_width=True):

            try:

                file_path = DATA_DIR / Path(uploaded_file.name).name

                with open(file_path, "wb") as file:
                    file.write(uploaded_file.getbuffer())

                with st.spinner("Processing document and generating embeddings..."):

                    result = process_document(uploaded_file)

                st.success(result)
                st.balloons()

            except Exception as e:
                st.error(f"Processing failed: {e}")


# --------------------------------------------------
# AI ASSISTANT
# --------------------------------------------------

elif page == "AI Assistant":

    st.markdown('<div class="main-title">🤖 AI Document Assistant</div>',
                unsafe_allow_html=True)

    st.markdown(
        '<div class="subtitle">Ask questions and retrieve knowledge from your documents.</div>',
        unsafe_allow_html=True
    )

    document_counts = get_documents()
    document_names = sorted(document_counts.keys())

    if not document_names:

        st.warning("No indexed documents found. Upload a document first.")

    else:

        selected_document = st.selectbox(
            "Knowledge Source",
            ["All Documents"] + document_names
        )

        question = st.text_input(
            "Ask your question",
            placeholder="Example: Summarise the main points of this document..."
        )

        if st.button("✨ Generate Answer", use_container_width=True):

            if not question.strip():

                st.warning("Please enter a question.")

            else:

                file_name = (
                    None if selected_document == "All Documents"
                    else selected_document
                )

                with st.spinner("Gemini is searching your documents..."):

                    try:

                        answer, sources = ask_document(
                            question,
                            file_name=file_name
                        )

                        st.markdown("### 💡 AI Response")

                        st.markdown(
                            f'<div class="info-card">{answer}</div>',
                            unsafe_allow_html=True
                        )

                        st.markdown("### 📚 Retrieved Sources")

                        for source in sources:

                            st.markdown(
                                f"""
                                <div class="info-card">
                                    📄 <b>{source.get("file_name", "Unknown")}</b>
                                    <br>
                                    <small style="color:#A78BFA;">
                                    Page: {source.get("page", "N/A")}
                                    &nbsp; | &nbsp;
                                    Sheet: {source.get("sheet_name", "N/A")}
                                    </small>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                    except Exception as e:
                        st.error(f"AI Assistant Error: {e}")


# --------------------------------------------------
# MCP EXCEL TOOLS
# --------------------------------------------------

elif page == "MCP Tools":

    st.markdown('<div class="main-title">📊 MCP Excel Assistant</div>',
                unsafe_allow_html=True)

    st.markdown(
        '<div class="subtitle">Analyse Excel data using Gemini AI and MCP tools.</div>',
        unsafe_allow_html=True
    )

    excel_files = get_excel_files()

    if not excel_files:

        st.warning("No Excel files found in the data folder.")

    else:

        selected_file = st.selectbox(
            "Select Excel File",
            excel_files,
            format_func=lambda file: file.name
        )

        st.markdown("### Ask your data question")

        question = st.text_input(
            "Natural language query",
            placeholder="Calculate total Sales..."
        )

        if st.button("⚡ Run MCP Analysis", use_container_width=True):

            if not question.strip():

                st.warning("Please enter a question.")

            else:

                file_path = str(selected_file.resolve())

                prompt = f"""
                User question: {question}

                Excel file path: {file_path}

                Use the appropriate MCP tool to answer the user's question.
                Always use the exact Excel file path provided above.
                """

                with st.spinner("Gemini is analysing your Excel file..."):

                    try:

                        result = asyncio.run(
                            run_mcp_assistant(prompt)
                        )

                        st.markdown("### 📈 Analysis Result")

                        st.markdown(
                            f'<div class="info-card">{result}</div>',
                            unsafe_allow_html=True
                        )

                    except Exception as e:
                        st.error(f"MCP Error: {e}")


# --------------------------------------------------
# MY DOCUMENTS
# --------------------------------------------------

elif page == "My Documents":

    st.markdown('<div class="main-title">📁 My Documents</div>',
                unsafe_allow_html=True)

    st.markdown(
        '<div class="subtitle">Manage your indexed documents and knowledge base.</div>',
        unsafe_allow_html=True
    )

    document_counts = get_documents()
    total_chunks = sum(document_counts.values())

    col1, col2 = st.columns(2)

    col1.metric("Total Documents", len(document_counts))
    col2.metric("Total Chunks", total_chunks)

    st.divider()

    if not document_counts:

        st.info("No documents found.")

    else:

        st.markdown("### Your Documents")

        for file_name, chunk_count in document_counts.items():

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    st.markdown(f"**📄 {file_name}**")

                    st.caption(
                        f"{Path(file_name).suffix.upper()} · "
                        f"{chunk_count} indexed chunks"
                    )

                with col2:

                    if st.button("Delete", key=f"delete_{file_name}"):

                        st.session_state["delete_file"] = file_name

        if "delete_file" in st.session_state:

            file_to_delete = st.session_state["delete_file"]

            st.warning(f"Confirm deletion of {file_to_delete}?")

            col1, col2 = st.columns(2)

            with col1:

                if st.button("Confirm Delete"):

                    collection.delete(
                        where={"file_name": file_to_delete}
                    )

                    file_path = (DATA_DIR / Path(file_to_delete).name).resolve()

                    if file_path.parent == DATA_DIR.resolve():
                        if file_path.is_file():
                            file_path.unlink()

                    del st.session_state["delete_file"]

                    st.success("Document deleted successfully.")
                    st.rerun()

            with col2:

                if st.button("Cancel"):
                    del st.session_state["delete_file"]
                    st.rerun()

        st.divider()

        st.markdown("### ⚠️ Clear All Documents")

        confirm_clear = st.checkbox(
            "I understand that all indexed documents will be permanently deleted."
        )

        if st.button(
            "Clear All Documents",
            disabled=not confirm_clear
        ):

            for file_name in list(document_counts.keys()):

                collection.delete(
                    where={"file_name": file_name}
                )

                file_path = (DATA_DIR / Path(file_name).name).resolve()

                if file_path.parent == DATA_DIR.resolve():
                    if file_path.is_file():
                        file_path.unlink()

            st.success("All indexed documents deleted.")
            st.rerun()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div class="footer">
        DocuMind AI · Intelligent Document Analysis<br>
        Powered by Gemini AI · RAG · ChromaDB · MCP
    </div>
    """,
    unsafe_allow_html=True
)
