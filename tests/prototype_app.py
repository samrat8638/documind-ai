import streamlit as st
from config import api_key
from google import genai
from document_processing.pdf_processor import extract_pdf
from document_processing.excel_processor import extract_excel
from document_processing.csv_processor import extract_csv
from document_processing.docx_processor import extract_docx
from document_processing.txt_processor import extract_txt
from document_processing.document_loader import load_document

client = genai.Client(
    api_key=api_key
)

# Page configuration

st.set_page_config(
    page_title="AI DOCUMENT SCANNER",
    page_icon="📃",
    layout="wide"
)
# Application title
st.title("📄 AI Document Scanner")

st.write(
    "Upload your documents and interact with AI."
)

st.divider()

# Sidebar
with st.sidebar:
    st.title("Document Manager")
    uploaded_file = st.file_uploader(
        "Upload your document",
        type=["pdf","xlsx", "xlsm",".csv",".docx",".txt"]
    )
    if uploaded_file:
        st.success(uploaded_file.name)

if uploaded_file:
    
    if st.button("Process Document"):
        
        with st.spinner("Processing document....."):
            
            documents = load_document(uploaded_file)
            
            st.success("Document processed successfully!")
            
            for index , document in enumerate(documents,start=1):
                
                st.subheader(f"Document Part {index}")
                
                st.json(document["metadata"])
                
                st.text_area(
                    "Extracted Content",
                    document["content"],
                    height=200,
                    key=f"document_{index}"
                )











# if uploaded_file:
    
#     file_name = uploaded_file.name.lower()
    
#     if file_name.endswith(".pdf"):
    
#         if st.button("Extract PDF Text"):
#             with st.spinner("Extracting PDF ..."):
#                 extracted_data = extract_pdf(uploaded_file)
                
#                 for page in extracted_data:
                    
#                     st.subheader(f"Page{page['page']}")
                    
#                     st.text_area(
#                         "Extracted Content",
#                         page["content"],
#                         height=200
#                     )
    
#     elif file_name.endswith((".xlsx",".xlsm")):
        
#         if st.button("Extract Excel Data"):
#             extracted_sheets = extract_excel(uploaded_file)
            
#             for sheet_name,df in extracted_sheets.items():
#                 st.subheader(f"Sheet;{sheet_name}")
#                 st.write(f"Total Rows:{len(df)}")
#                 st.write(f"Total Columns:{len(df.columns)}")
#                 st.dataframe(df,use_container_width=True)
    
#     elif file_name.endswith(".csv"):
        
#         if st.button("Extract CSV"):
#             df = extract_csv(uploaded_file)
#             st.subheader("CSV DATA")
#             st.write(f"Total Rows:{len(df)}")
#             st.write(f"Total Columns:{len(df.columns)}")
#             st.dataframe(df,use_container_width=True)
    
#     elif file_name.endswith(".docx"):
        
#         if st.button("Extract DOCX"):
            
#             extracted_data = extract_docx(uploaded_file)
            
#             st.subheader("Document Paragraphs")
            
#             for paragraph in extracted_data["paragraphs"]:
                
#                 st.write(paragraph)
            
#             st.subheader("Document Tables")
            
#             for index , table in enumerate(
#                 extracted_data["tables"],start=1
#             ):
#                 st.write(f"Table{index}")
#                 st.table(table)    
    
#     elif file_name.endswith(".txt"):
        
#         if st.button("Extract TXT"):
            
#             content = extract_txt(uploaded_file)
            
#             st.subheader("Extracted Text")
            
#             st.text_area(
#                 "Document Content",
#                 content,
#                 height=400
#             )
           
    
# Main interface

st.subheader("AI Document Assistant")

user_query = st.text_input(
    "Ask something to Gemini:"
)

if st.button("Generate Response"):
    if user_query:
        with st.spinner("Gemini is thinking..."):
            response = client.models.generate_content(
                model="gemini-3.6-flash",
                contents=user_query
            )
            
            st.write(response.text)
    else:
        st.warning("Please enter a question.")
        