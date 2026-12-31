from google import genai
from config import api_key
from rag.embeddings import generate_embeddings
from rag.vector_store import search_documents


client = genai.Client(api_key=api_key)


def generate_answer(question: str, context: str) -> str:
    prompt = f"""
You are DocuMind AI, a helpful document-analysis assistant.

Answer the user's question using only the supplied document context.
- Give a direct answer first.
- Use short paragraphs and bullet points when useful.
- Explain technical terms in simple language.
- Do not invent facts or use outside knowledge.
- If the context does not contain the answer, clearly say:
  "I couldn't find this information in the selected document(s)."
- Do not mention that you searched the web or used sources unless the context says so.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

Write a clear, user-friendly answer in Markdown.
"""

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    return response.text or "I couldn't generate an answer. Please try again."


def ask_document(question: str, file_name: str = None):
    query_embedding = generate_embeddings([question])[0]

    results = search_documents(
        query_embedding=query_embedding,
        n_results=3,
        file_name=file_name
    )

    documents = (results.get("documents") or [[]])[0]
    metadatas = (results.get("metadatas") or [[]])[0]
    distances = (results.get("distances") or [[]])[0]

    if not documents:
        return (
            "I couldn't find relevant information in the selected document(s). "
            "Try asking a more specific question or upload the required document.",
            []
        )

    context_parts = []
    sources = []

    for index, (document, metadata) in enumerate(zip(documents, metadatas)):
        metadata = metadata or {}
        source_name = metadata.get("file_name", "Unknown document")

        location_parts = []
        if metadata.get("page") is not None:
            location_parts.append(f"Page {metadata['page']}")
        if metadata.get("sheet_name"):
            location_parts.append(f"Sheet: {metadata['sheet_name']}")

        location = " · ".join(location_parts) if location_parts else "Location not provided"
        context_parts.append(
            f"Source {index + 1}: {source_name} ({location})\n{document}"
        )

        source = dict(metadata)
        source["file_name"] = source_name
        source["content"] = document
        source["location"] = location
        if index < len(distances):
            source["distance"] = distances[index]
        sources.append(source)

    context = "\n\n---\n\n".join(context_parts)
    answer = generate_answer(question, context)

    return answer, sources
