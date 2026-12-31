from rag.generation import generate_answer

context = """
The AI Document Scanner supports PDF, Excel, CSV, DOCX and TXT files.
It uses ChromaDB for vector storage and Gemini for answer generation.
"""

question = "Which file formats does the AI Document Scanner support?"

answer = generate_answer(question, context)

print("Question:", question)
print("\nGemini Answer:", answer)