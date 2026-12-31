import streamlit as st

from rag.pipeline import process_document

from rag.vector_store import collection


# upload_file = st.file_uploader(
#     "Upload a document",
#     type=["pdf", "xlsx", "xlsm", "csv", "docx", "txt"]
# )

# if upload_file is not None:
    
#     if st.button("Process Document"):
        
#         with st.spinner("Processing document..."):
            
#             result = process_document(upload_file)
            
#             st.success(result)


print("Total Stored Chunks:", collection.count())

results = collection.get(
    include=["documents", "metadatas"]
)

for document,metadata in zip(
    results["documents"],
    results["metadatas"]
):
    print("\nDocument:", document[:150])
    print("Metadata:", metadata)
    