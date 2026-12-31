import re

def clean_text(text):
    
    #remove extra spaces
    
    text = re.sub(r"[\t]+"," ",text)
    
    # Remove excessive blank lines
    text = re.sub(r"\n\s*\n+","\n\n",text)
    
    #Remove leading and trailing spaces
    text = text.strip()
    
    return text
    
    