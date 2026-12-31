#piple line to convert every different output into a single format for rag use case
#Problem holo, RAG pipeline-ke ei five types separately handle korte hobe.
#Common Document Processing Pipeline
from document_processing.pdf_processor import extract_pdf
from document_processing.excel_processor import extract_excel
from document_processing.csv_processor import extract_csv
from document_processing.docx_processor import extract_docx
from document_processing.txt_processor import extract_txt

def load_document(file):
    
    file_name = file.name
    file_type = file_name.split(".")[-1].lower()
    
    extract_documents = []
    
    #pdf
    
    if file_type == "pdf":
        pages = extract_pdf(file)
        
        for page in pages:
            extract_documents.append({
                "content":page["content"],
                "metadata":{
                    "file_name":file_name,
                    "file_type":file_type,
                    "page":page["page"]
                }
            })
    elif file_type in ["xlsx","xlsm"]:
        
        sheets = extract_excel(file)
        
        for sheet_name , df in sheets.items():
            
            extract_documents.append({
                "content":df.to_csv(index=False),
                "metadata":{
                    "file_name":file_name,
                    "file_type":file_type,
                    "sheet_name":sheet_name
                }
            })
    #csv
    elif file_type == "csv":
        
        df = extract_csv(file)
        
        extract_documents.append({
            "content":df.to_csv(index=False),
            "metadata":{
                "file_name":file_name,
                "file_type":file_type
            }
        })
    
    # DOCX
    elif file_type == "docx":
        
        data = extract_docx(file)
        content ="\n".join(data["paragraphs"])
        
        for index,table in enumerate(data["tables"],start=1):
            
            content+=f"\n\nTable{index}\n"
            
            for row in table:
                
                content+="|".join(row)+"\n"
                
        extract_documents.append({
            "content":content,
            "metadata":{
                "file_name":file_name,
                "file_type":file_type
            }
        })
    
    #txt
    elif file_type == "txt":
        
        content = extract_txt(file)
        
        extract_documents.append({
            "content":content,
            "metadata":{
                "file_name":file_name,
                "file_type":file_type
            }
        })
    else:
        raise ValueError("Unsupported document format")
    
    return extract_documents
         
    
    
    

