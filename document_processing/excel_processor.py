import pandas as pd

def extract_excel(file):
    extracted_sheets={}
    
    with pd.ExcelFile(file) as workbook:
        for sheet_name in workbook.sheet_names:
            df = workbook.parse(sheet_name)
            extracted_sheets[sheet_name]=df
    return extracted_sheets