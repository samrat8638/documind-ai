from google import genai
from config import api_key
from rag.embeddings import generate_embeddings
from rag.vector_store import search_documents


client = genai.Client(
    api_key=api_key
)


def generate_answer(question,context):
    
    prompt = f"""
    Answer the question using only the provided context.

    If the answer is not available in the context,
    clearly say that the information is not available.

    Context:
    {context}

    Question:
    {question}
    """
    
    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents= prompt
    )
    
    return response.text

def ask_document(question, file_name=None):

    query_embedding = generate_embeddings([question])[0]

    results = search_documents(
        query_embedding=query_embedding,
        n_results=3,
        file_name=file_name
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    if not documents:
        return "No relevant information found in the selected document.", []

    context_parts = []

    for document, metadata in zip(documents, metadatas):

        source = metadata.get("file_name", "Unknown file")

        if "page" in metadata:
            source += f", Page {metadata['page']}"

        if "sheet_name" in metadata:
            source += f", Sheet {metadata['sheet_name']}"

        context_parts.append(
            f"Source: {source}\nContent: {document}"
        )

    context = "\n\n".join(context_parts)

    answer = generate_answer(question, context)

    return answer, metadatas