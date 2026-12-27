import os
import requests
import chromadb

from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter


# Configuration

OLLAMA_URL = "http://localhost:11434"
LLM_MODEL = "llama3.2"
EMBED_MODEL = "nomic-embed-text"

DOCUMENT_FOLDER = "documents"
CHROMA_FOLDER = "chroma_db"


# ChromaDB

client = chromadb.PersistentClient(
    path=CHROMA_FOLDER
)

collection = client.get_or_create_collection(
    name="laboratory_sop"
)


# Read documents

def load_documents():

    documents = []

    for filename in os.listdir(DOCUMENT_FOLDER):

        filepath = os.path.join(
            DOCUMENT_FOLDER,
            filename
        )

        if filename.endswith(".txt"):

            with open(
                filepath,
                "r",
                encoding="utf-8"
            ) as file:

                text = file.read()

                documents.append({
                    "text": text,
                    "source": filename
                })

        elif filename.endswith(".pdf"):

            reader = PdfReader(filepath)

            for page_number, page in enumerate(
                reader.pages,
                start=1
            ):

                text = page.extract_text() or ""

                documents.append({
                    "text": text,
                    "source": filename,
                    "page": page_number
                })

    return documents


# Generate embeddings

def generate_embedding(text):

    response = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={
            "model": EMBED_MODEL,
            "input": text
        },
        timeout=1200
    )

    response.raise_for_status()

    return response.json()["embeddings"][0]


# Process and store documents

def index_documents():

    documents = load_documents()

    if not documents:
        return "No SOP documents found."

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=100
    )

    chunks = []

    for document in documents:

        text_chunks = splitter.split_text(
            document["text"]
        )

        for index, chunk in enumerate(text_chunks):

            chunks.append({
                "text": chunk,
                "source": document["source"],
                "page": document.get("page", "N/A"),
                "chunk": index
            })

    ids = []
    embeddings = []
    texts = []
    metadatas = []

    for index, chunk in enumerate(chunks):

        embedding = generate_embedding(
            chunk["text"]
        )

        ids.append(f"sop_chunk_{index}")
        embeddings.append(embedding)
        texts.append(chunk["text"])

        metadatas.append({
            "source": chunk["source"],
            "page": str(chunk["page"])
        })

    # Replace previous indexed records

    existing = collection.get()

    if existing["ids"]:
        collection.delete(
            ids=existing["ids"]
        )

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas
    )

    return f"Successfully indexed {len(chunks)} SOP chunks."


# Retrieve relevant information

def retrieve_sop_context(question):

    question_embedding = generate_embedding(
        question
    )

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=3
    )

    if not results["documents"]:
        return [], []

    retrieved_documents = results["documents"][0]
    metadata = results["metadatas"][0]

    return retrieved_documents, metadata
SYSTEM_PROMPT = """
You are an AI assistant for a diagnostic laboratory
management system.

STRICT RULES:

1. Answer using only the supplied document context.
2. Do not invent laboratory procedures.
3. Do not invent reference ranges or QC limits.
4. If information is unavailable, say:
   "Insufficient information in the available documents."
5. Clearly distinguish documented facts from suggestions.
6. Provide the source document name.
7. Do not independently authorize laboratory results.
8. Recommend authorized human review for important
   laboratory decisions.
"""
   

# Generate grounded answer

def ask_sop_assistant(question):

    documents, metadata = retrieve_sop_context(
        question
    )

    if not documents:
        return "No relevant SOP information was found."

    context = "\n\n".join(documents)

    prompt = f"""
{SYSTEM_PROMPT}

SOP CONTEXT:
{context}

SOURCE MATADATA:
{metadata}

USER QUESTION:
{question}
"""

    response = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": LLM_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0.1
            }
        },
        timeout=600
    )

    response.raise_for_status()

    answer = response.json()["message"]["content"]

    sources = []

    for item in metadata:

        source = (
            f"{item['source']} "
            f"(Page: {item['page']})"
        )

        if source not in sources:
            sources.append(source)

    return answer + "\n\nSources:\n" + "\n".join(sources)