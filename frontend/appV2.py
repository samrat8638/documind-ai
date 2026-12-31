import asyncio
import sys
from collections import Counter
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from rag.vector_store import collection
from rag.pipeline import process_document
from rag.generation import ask_document
from mcp_server.gemini_mcp_client import run_mcp_assistant


# --------------------------- Styling ---------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] { font-family: Inter, sans-serif; }
    .stApp {
        background:
          radial-gradient(circle at 88% 0%, rgba(112, 30, 175, .30), transparent 32%),
          linear-gradient(135deg, #090b1b 0%, #10102a 55%, #0b1020 100%);
        color: #f4f5ff;
    }
    [data-testid="stSidebar"] {
        background: #101126;
        border-right: 1px solid #252747;
    }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span { color: #c7c9df !important; }
    [data-testid="stSidebar"] h1 { color: #fff !important; }

    .hero-title {
        color: #f5f4ff; font-size: clamp(28px, 3vw, 46px);
        line-height: 1.15; font-weight: 800; margin: 4px 0 24px;
    }
    .hero-title span {
        background: linear-gradient(90deg, #54dff2, #bd7cff);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .muted { color: #a8acc8; }
    .panel {
        background: rgba(22, 23, 53, .92);
        border: 1px solid #303258; border-radius: 18px;
        padding: 20px; min-height: 100%;
        box-shadow: 0 12px 32px rgba(0,0,0,.12);
    }
    .metric-panel {
        background: rgba(23, 25, 57, .94);
        border: 1px solid #303258; border-radius: 17px;
        padding: 17px 22px; min-height: 96px;
    }
    .metric-label { color: #aeb2d0; font-size: 14px; }
    .metric-value { font-size: 30px; font-weight: 800; margin-top: 2px; }
    .cyan { color: #58e2f1; }
    .violet { color: #c39aff; }
    .pink { color: #f59acb; }

    .stButton > button {
        color: #fff; border: 0; border-radius: 10px;
        font-weight: 650; min-height: 42px;
        background: linear-gradient(100deg, #7838e9, #c51b91);
    }
    .stButton > button:hover {
        color: #fff; border: 1px solid #5ce4f3;
        background: linear-gradient(100deg, #8b49f5, #d52aa1);
    }
    .stTextInput input, .stTextArea textarea, [data-baseweb="select"] > div {
        background: #11132d !important; color: #f4f5ff !important;
        border: 1px solid #3b3e69 !important; border-radius: 10px !important;
    }
    [data-testid="stFileUploader"] {
        background: #171936; border: 1px dashed #39d9ef;
        border-radius: 16px; padding: 12px;
    }
    [data-testid="stMetric"] {
        background: rgba(23,25,57,.94); border: 1px solid #303258;
        border-radius: 16px; padding: 16px 20px;
    }
    [data-testid="stMetricLabel"] { color: #aeb2d0 !important; }
    [data-testid="stMetricValue"] { color: #f5f4ff !important; }
    .doc-row {
        background: #171936; border: 1px solid #303258;
        border-radius: 12px; padding: 13px 15px; margin: 9px 0;
    }
    .answer-box {
        background: #202141; border: 1px solid #454574;
        border-radius: 15px; padding: 18px 20px; margin-top: 8px;
    }
    .source-pill {
        display: inline-block; margin: 6px 6px 0 0; padding: 7px 12px;
        border-radius: 20px; background: #123b4a; color: #62e7f3;
        font-size: 12px; font-weight: 700;
    }
    .footer { text-align:center; color:#777d9f; font-size:12px; padding:24px 0 8px; }
    div[data-testid="stRadio"] > label { display:none; }
    div[data-testid="stRadio"] div[role="radiogroup"] { gap: 7px; }
    div[data-testid="stRadio"] label {
        padding: 8px 10px; border-radius: 9px; width: 100%;
    }
    div[data-testid="stRadio"] label:hover { background: #202141; }
    hr { border-color: #303258; }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------- Data helpers ---------------------------

def get_document_counts():
    stored = collection.get(include=["metadatas"])
    metadata_list = stored.get("metadatas") or []
    return Counter(
        item["file_name"]
        for item in metadata_list
        if item and item.get("file_name")
    )


def get_excel_files():
    patterns = ("*.xlsx", "*.xls", "*.xlsm")
    files = []
    for pattern in patterns:
        files.extend(DATA_DIR.glob(pattern))
    return sorted(set(files), key=lambda item: item.name.lower())


def go_to(page_name):
    # Streamlit runs callbacks before rebuilding the widgets on the next rerun.
    st.session_state["navigation"] = page_name


def render_metric(label, value, accent):
    st.markdown(
        f"""
        <div class="metric-panel">
          <div class="metric-label">{label}</div>
          <div class="metric-value {accent}">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_recent_documents(document_counts):
    if not document_counts:
        st.markdown('<div class="muted">No documents indexed yet.</div>', unsafe_allow_html=True)
        return
    for file_name, chunk_count in list(sorted(document_counts.items()))[:5]:
        suffix = Path(file_name).suffix.replace(".", "").upper() or "FILE"
        st.markdown(
            f"""
            <div class="doc-row">
              <b>{suffix}</b> &nbsp; {file_name}<br>
              <span class="muted" style="font-size:12px;">{chunk_count} chunks · Ready</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_sources(sources):
    if not sources:
        st.info("No source passages were retrieved for this answer.")
        return

    badges = []
    for source in sources:
        file_type = Path(source.get("file_name", "")).suffix.replace(".", "").upper() or "DOC"
        location = source.get("location", "Location not provided")
        badges.append(f'<span class="source-pill">{file_type} · {location}</span>')
    st.markdown("".join(badges), unsafe_allow_html=True)

    with st.expander("View retrieved passages", expanded=False):
        for index, source in enumerate(sources, start=1):
            st.markdown(f"**{index}. {source.get('file_name', 'Unknown document')}**")
            st.caption(source.get("location", "Location not provided"))
            st.write(source.get("content", "Source text unavailable"))
            if index != len(sources):
                st.divider()


# --------------------------- Sidebar navigation ---------------------------

PAGES = ["Scan & Ask", "Dashboard", "My Documents", "Excel Tools"]
if "navigation" not in st.session_state:
    st.session_state["navigation"] = "Scan & Ask"

with st.sidebar:
    st.markdown("# 📚 DocuMind AI")
    st.caption("INTELLIGENT DOCUMENT WORKSPACE")
    st.divider()

    page = st.radio(
        "Navigation",
        PAGES,
        key="navigation",
        label_visibility="collapsed",
        format_func=lambda value: {
            "Scan & Ask": "✨  Scan & Ask",
            "Dashboard": "▦  Dashboard",
            "My Documents": "▤  My Documents",
            "Excel Tools": "▥  Excel Tools",
        }[value],
    )

    st.divider()
    st.caption("AI ENGINE")
    st.markdown("**Gemini AI**")
    st.caption("Language model")
    st.markdown("**ChromaDB**")
    st.caption("Vector database")
    st.markdown("**MCP**")
    st.caption("Excel tool integration")
    st.divider()
    st.caption("Gemini · ChromaDB · MCP")


# --------------------------- Scan & Ask ---------------------------

if page == "Scan & Ask":
    counts = get_document_counts()
    total_chunks = sum(counts.values())
    excel_count = len(get_excel_files())

    st.markdown(
        '<div class="hero-title">Scan a document. <span>Ask anything.</span></div>',
        unsafe_allow_html=True,
    )

    m1, m2, m3 = st.columns(3)
    with m1:
        render_metric("Documents", len(counts), "cyan")
    with m2:
        render_metric("Indexed chunks", total_chunks, "violet")
    with m3:
        render_metric("Excel files", excel_count, "pink")

    st.write("")
    left, right = st.columns([0.92, 1.58], gap="medium")

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("### 📄 Drop a file to scan")
        st.caption("PDF, Excel, CSV, Word, TXT")
        uploaded_file = st.file_uploader(
            "Choose a document",
            type=["pdf", "xlsx", "xls", "csv", "docx", "txt"],
            label_visibility="collapsed",
            key="scan_upload",
        )
        if uploaded_file:
            st.caption(f"Selected: {uploaded_file.name}")
            if st.button("🚀 Scan and index", key="scan_process", use_container_width=True):
                try:
                    target_path = DATA_DIR / Path(uploaded_file.name).name
                    target_path.write_bytes(uploaded_file.getbuffer())
                    with st.spinner("Extracting text and indexing document..."):
                        uploaded_file.seek(0)
                        result = process_document(uploaded_file)
                    st.success(result if isinstance(result, str) else "Document indexed successfully.")
                    st.rerun()
                except Exception as error:
                    st.error(f"Document processing failed: {error}")

        st.markdown("### Recent documents")
        render_recent_documents(counts)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("### 💬 Ask your documents")

        document_names = sorted(counts.keys())
        if document_names:
            selected_document = st.selectbox(
                "Knowledge source",
                ["All Documents"] + document_names,
                key="scan_knowledge_source",
            )
            question = st.text_input(
                "Your question",
                placeholder="Ask about your documents...",
                key="scan_question",
                label_visibility="collapsed",
            )
            if st.button("✨ Ask", key="scan_ask", use_container_width=True):
                if not question.strip():
                    st.warning("Please enter a question.")
                else:
                    filter_name = None if selected_document == "All Documents" else selected_document
                    try:
                        with st.spinner("Searching relevant passages and preparing an answer..."):
                            answer, sources = ask_document(question.strip(), file_name=filter_name)
                        st.markdown("### 💡 AI response")
                        st.markdown('<div class="answer-box">', unsafe_allow_html=True)
                        st.markdown(answer)
                        st.markdown("</div>", unsafe_allow_html=True)
                        st.markdown("### 📚 Retrieved sources")
                        render_sources(sources)
                    except Exception as error:
                        st.error(f"Unable to answer this question: {error}")
        else:
            st.info("Upload and index a document to start asking questions.")
        st.markdown("</div>", unsafe_allow_html=True)


# --------------------------- Dashboard ---------------------------

elif page == "Dashboard":
    counts = get_document_counts()
    st.markdown('<div class="hero-title">Your workspace. <span>At a glance.</span></div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    a.metric("Documents", len(counts))
    b.metric("Indexed chunks", sum(counts.values()))
    c.metric("Excel files", len(get_excel_files()))
    st.divider()
    st.markdown("### Quick actions")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**📄 Scan & Ask**")
        st.caption("Upload documents and ask questions.")
        st.button("Open Scan & Ask", key="dash_scan", on_click=go_to, args=("Scan & Ask",), use_container_width=True)
    with c2:
        st.markdown("**📁 My Documents**")
        st.caption("Review and manage indexed files.")
        st.button("Manage documents", key="dash_docs", on_click=go_to, args=("My Documents",), use_container_width=True)
    with c3:
        st.markdown("**📊 Excel Tools**")
        st.caption("Analyse spreadsheets using MCP tools.")
        st.button("Open Excel Tools", key="dash_excel", on_click=go_to, args=("Excel Tools",), use_container_width=True)
    st.markdown("### Recent documents")
    render_recent_documents(counts)


# --------------------------- My Documents ---------------------------

elif page == "My Documents":
    counts = get_document_counts()
    st.markdown('<div class="hero-title">My <span>Documents.</span></div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    c1.metric("Documents", len(counts))
    c2.metric("Indexed chunks", sum(counts.values()))
    st.divider()

    if not counts:
        st.info("No documents found. Upload a document from Scan & Ask.")
    else:
        for file_name, chunk_count in sorted(counts.items()):
            with st.container(border=True):
                left, right = st.columns([5, 1])
                left.markdown(f"**📄 {file_name}**")
                left.caption(f"{Path(file_name).suffix.upper().lstrip('.')} · {chunk_count} indexed chunks")
                if right.button("Delete", key=f"delete_{file_name}"):
                    st.session_state["pending_delete"] = file_name

        pending = st.session_state.get("pending_delete")
        if pending:
            st.warning(f"Delete {pending} and its indexed chunks?")
            yes, no = st.columns(2)
            if yes.button("Confirm delete", key="confirm_delete"):
                collection.delete(where={"file_name": pending})
                file_path = (DATA_DIR / Path(pending).name).resolve()
                if file_path.parent == DATA_DIR.resolve() and file_path.is_file():
                    file_path.unlink()
                del st.session_state["pending_delete"]
                st.success("Document deleted.")
                st.rerun()
            if no.button("Cancel", key="cancel_delete"):
                del st.session_state["pending_delete"]
                st.rerun()

        st.divider()
        confirm = st.checkbox("I understand that all indexed documents will be deleted.")
        if st.button("Clear all indexed documents", disabled=not confirm):
            for file_name in list(counts):
                collection.delete(where={"file_name": file_name})
                file_path = (DATA_DIR / Path(file_name).name).resolve()
                if file_path.parent == DATA_DIR.resolve() and file_path.is_file():
                    file_path.unlink()
            st.success("All indexed documents have been deleted.")
            st.rerun()


# --------------------------- Excel Tools ---------------------------

elif page == "Excel Tools":
    st.markdown('<div class="hero-title">Excel <span>Tools.</span></div>', unsafe_allow_html=True)
    st.caption("Ask questions about your spreadsheet. Gemini will select the appropriate MCP tool.")
    excel_files = get_excel_files()

    if not excel_files:
        st.info("No Excel files found. Upload an Excel file from Scan & Ask first.")
    else:
        selected_file = st.selectbox("Select Excel file", excel_files, format_func=lambda item: item.name)
        question = st.text_input("What would you like to analyse?", placeholder="Example: Calculate total Sales")
        if st.button("⚡ Run analysis", use_container_width=True):
            if not question.strip():
                st.warning("Please enter a question.")
            else:
                prompt = (
                    f"User question: {question.strip()}\\n"
                    f"Excel file path: {selected_file.resolve()}\\n"
                    "Use the appropriate MCP tool and the exact file path above."
                )
                try:
                    with st.spinner("Gemini is analysing the spreadsheet..."):
                        result = asyncio.run(run_mcp_assistant(prompt))
                    st.markdown("### 📈 Analysis result")
                    st.markdown('<div class="answer-box">', unsafe_allow_html=True)
                    st.write(result)
                    st.markdown("</div>", unsafe_allow_html=True)
                except Exception as error:
                    st.error(f"MCP analysis failed: {error}")


st.markdown(
    '<div class="footer">DocuMind AI · Intelligent Document Analysis · Powered by Gemini AI, RAG, ChromaDB and MCP</div>',
    unsafe_allow_html=True,
)
