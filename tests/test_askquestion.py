from rag.generation import ask_document

answer, sources = ask_document(
    "Which file formats does the AI Document Scanner support?"
)

print("Answer:", answer)
print("Sources:", sources)