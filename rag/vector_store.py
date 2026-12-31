import chromadb
import uuid

# Create persistent ChromaDB client

client = chromadb.PersistentClient(
    path="./chroma_db")

# Create or connect to collection

collection = client.get_or_create_collection(
    name="document_collection"
)


def store_documents(chunks,embeddings,metadatas):
    
    if not chunks:
        return " No content found in document"
    
    file_name = metadatas[0]["file_name"]
    
    #delete previous version
    collection.delete(
        where={"file_name": file_name}
    )
    
    
    ids =[]
    for _ in chunks:
        ids.append(str(uuid.uuid4())) 
    
    
    collection.add(
        documents=chunks,
        embeddings=embeddings.tolist(),
        metadatas=metadatas,
        ids=ids
        
    )
    
    return "Documents stored successfully"


def search_documents(query_embedding, n_results=3, file_name=None):

    search_params = {
        "query_embeddings": [query_embedding.tolist()],
        "n_results": n_results
    }

    if file_name:
        search_params["where"] = {
            "file_name": file_name
        }

    results = collection.query(**search_params)

    return results