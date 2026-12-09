# from pathlib import Path
# from app.services.ingestion import load_file, chunk_documents
# from app.rag.vectorstore import add_documents

# sample_file = Path("data/sample_kb/company_it_handbook.md")

# docs = load_file(sample_file)
# print(f"Loaded {len(docs)} document(s) from {sample_file}")

# chunks = chunk_documents(docs)
# print(f"Created {len(chunks)} chunk(s)")

# add_documents(chunks)
# print("Added chunks to Pinecone vector store successfully!")

import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8080, reload=True)