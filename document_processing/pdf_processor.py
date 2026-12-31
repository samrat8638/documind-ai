import pymupdf
# import  fitz

def extract_pdf(file):
    pdf = pymupdf.open(
        stream= file.getvalue(),
        filetype="pdf"
    )
    
    extracted_text = []
    
    for page_number,page in enumerate(pdf,start=1):
        text = page.get_text()
        
        extracted_text.append({
            "page":page_number,
            "content":text
        })
    pdf.close()
    
    return extracted_text