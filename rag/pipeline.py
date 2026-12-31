from document_processing.document_loader import load_document
from document_processing.cleaning import clean_text

from rag.chucking import create_chunks
from rag.embeddings import generate_embeddings
from rag.vector_store import store_documents


def process_document(file):
    documents = load_document(file)
    
    all_chunks = []
    all_metadatas = []
    
    for document in documents:
        
        cleaned_text = clean_text(document["content"])
        
        chunks = create_chunks(cleaned_text)
        
        all_chunks.extend(chunks)
        
        for chunk in chunks:
            all_metadatas.append(document["metadata"])
    
    embeddings = generate_embeddings(all_chunks)
    
    result = store_documents(
        all_chunks,
        embeddings,
        all_metadatas
    )
    
    return result