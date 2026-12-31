from docx import Document

def extract_docx(file):
    doc = Document(file)
    
    extracted_data = {
        "paragraphs":[],
        "tables":[]
    }
    
    #extracting para
    for paragraph in doc.paragraphs:
        
        if paragraph.text.strip():
            extracted_data["paragraphs"].append(
                paragraph.text
            )
    #extracting_table
    for table in doc.tables:
        
        table_data = []
        
        for row in table.rows:
            row_data = []
            
            for cell in row.cells:
                
                row_data.append(cell.text)
            
            table_data.append(row_data)
        extracted_data["tables"].append(table_data)
    
    return extracted_data
            
        
        