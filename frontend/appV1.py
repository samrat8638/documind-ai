import streamlit as st

st.set_page_config(
    page_title="AI Document Scanner",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Document Scanner")
st.caption("Intelligent Document Analysis using RAG, MCP and Gemini AI")

st.divider()

# Sidebar
with st.sidebar:
    st.title("Navigation")

    page = st.radio(
        "Select Module",
        [
            "Upload Documents",
            "AI Assistant",
            "MCP Tools",
            "My Documents"
        ]
    )

# Main Content
if page == "Upload Documents":
    st.header("Upload Documents")

    uploaded_file = st.file_uploader(
        "Choose a document",
        type=["pdf", "xlsx", "xls", "csv", "docx", "txt"]
    )

    if uploaded_file is not None:

        st.success(f"Selected: {uploaded_file.name}")

        if st.button("Process Document"):

            import sys
            from pathlib import Path

            ROOT_DIR = Path(__file__).resolve().parent.parent
            sys.path.append(str(ROOT_DIR))

            from rag.pipeline import process_document

            file_path = ROOT_DIR / "data" / uploaded_file.name

            with open(file_path, "wb") as file:
                file.write(uploaded_file.getbuffer())

            with st.spinner("Processing document..."):

                try:
                    result = process_document(uploaded_file)
                    st.success(result)

                except Exception as e:
                    st.error(f"Processing failed: {e}")


elif page == "AI Assistant":

    st.header("AI Document Assistant")
    st.write("Ask questions across your uploaded documents.")

    import sys
    from pathlib import Path

    ROOT_DIR = Path(__file__).resolve().parent.parent
    sys.path.append(str(ROOT_DIR))

    from rag.vector_store import collection
    from rag.generation import ask_document

    # Get uploaded document names
    stored_data = collection.get(
        include=["metadatas"]
    )

    document_names = sorted(set(
        metadata["file_name"]
        for metadata in stored_data["metadatas"]
        if metadata and "file_name" in metadata
    ))

    # Document selection
    selected_document = st.selectbox(
        "Choose document",
        ["All Documents"] + document_names
    )

    question = st.text_input(
        "Enter your question",
        placeholder="What is this document about?"
    )

    if st.button("Ask AI"):

        if not question.strip():
            st.warning("Please enter a question.")

        else:
            file_name = (
                None if selected_document == "All Documents"
                else selected_document
            )

            with st.spinner("Gemini is analysing your documents..."):

                try:
                    answer, sources = ask_document(
                        question,
                        file_name=file_name
                    )

                    st.subheader("AI Answer")
                    st.write(answer)

                    st.subheader("Sources")

                    for source in sources:
                        st.write(source)

                except Exception as e:
                    st.error(f"Error: {e}")

elif page == "MCP Tools":

    import sys
    import asyncio
    from pathlib import Path

    ROOT_DIR = Path(__file__).resolve().parent.parent
    sys.path.append(str(ROOT_DIR))

    from mcp_server.gemini_mcp_client import run_mcp_assistant

    st.header("MCP Excel Assistant")
    st.write("Analyse Excel files using Gemini AI and MCP tools.")

    data_folder = ROOT_DIR / "data"

    excel_files = list(data_folder.glob("*.xlsx"))
    excel_files += list(data_folder.glob("*.xls"))

    if not excel_files:

        st.warning("No Excel files found. Please upload an Excel file first.")

    else:

        selected_file = st.selectbox(
            "Select Excel File",
            excel_files,
            format_func=lambda file: file.name
        )

        question = st.text_input(
            "Ask about your Excel data",
            placeholder="Calculate total Sales"
        )

        if st.button("Run MCP Analysis"):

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

                with st.spinner("Gemini is analysing Excel data..."):

                    try:

                        result = asyncio.run(
                            run_mcp_assistant(prompt)
                        )

                        st.subheader("Gemini Answer")
                        st.write(result)

                    except Exception as e:

                        st.error(f"MCP Error: {e}")
                        
elif page == "My Documents":

    import sys
    from pathlib import Path
    from collections import Counter

    ROOT_DIR = Path(__file__).resolve().parent.parent
    sys.path.append(str(ROOT_DIR))

    from rag.vector_store import collection

    st.header("My Documents")
    st.write("Manage your processed documents.")

    data_folder = ROOT_DIR / "data"

    stored_data = collection.get(include=["metadatas"])
    metadatas = stored_data["metadatas"]

    document_counts = Counter(
        metadata["file_name"]
        for metadata in metadatas
        if metadata and "file_name" in metadata
    )

    if not document_counts:

        st.info("No documents found.")

    else:

        col1, col2 = st.columns(2)

        col1.metric("Total Documents", len(document_counts))
        col2.metric("Total Chunks", len(metadatas))

        st.divider()

        # Individual document deletion
        st.subheader("Uploaded Documents")

        for file_name, chunk_count in document_counts.items():

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:
                    st.write(f"📄 **{file_name}**")
                    st.caption(
                        f"Type: {Path(file_name).suffix.upper()} | "
                        f"Chunks: {chunk_count}"
                    )

                with col2:

                    if st.button(
                        "Delete",
                        key=f"delete_{file_name}"
                    ):
                        st.session_state["delete_file"] = file_name

        # Delete confirmation
        if "delete_file" in st.session_state:

            file_to_delete = st.session_state["delete_file"]

            st.warning(
                f"Are you sure you want to delete {file_to_delete}?"
            )

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Confirm Delete"):

                    collection.delete(
                        where={"file_name": file_to_delete}
                    )

                    file_path = (data_folder / file_to_delete).resolve()

                    if file_path.parent == data_folder.resolve():
                        if file_path.is_file():
                            file_path.unlink()

                    del st.session_state["delete_file"]

                    st.success("Document deleted successfully!")
                    st.rerun()

            with col2:
                if st.button("Cancel Delete"):
                    del st.session_state["delete_file"]
                    st.rerun()

        st.divider()

        # Clear all documents
        st.subheader("Clear All Documents")

        confirm_clear = st.checkbox(
            "I understand that all indexed documents will be deleted."
        )

        if st.button(
            "Clear All Documents",
            type="primary",
            disabled=not confirm_clear
        ):

            file_names = list(document_counts.keys())

            for file_name in file_names:

                collection.delete(
                    where={"file_name": file_name}
                )

                file_path = (data_folder / file_name).resolve()

                if file_path.parent == data_folder.resolve():
                    if file_path.is_file():
                        file_path.unlink()

            st.success("All indexed documents deleted!")
            st.rerun()