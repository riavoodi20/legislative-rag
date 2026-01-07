from pathlib import Path
import json
import chromadb
from chromadb.utils import embedding_functions
from sentence_transformers import SentenceTransformer

PROCESSED_DIR = Path("data/processed")
DB_DIR = Path("data/chroma_db")

def load_all_chunks():
    """
    Load all processed chunks from JSON files.
    
    Returns:
        List of (text, metadata) tuples
    """
    all_chunks = []
    
    chunk_files = list(PROCESSED_DIR.glob("*_chunks.json"))
    
    if not chunk_files:
        print("No processed chunks found!")
        print("Run process_bills.py first!")
        return []
    
    print(f"Loading chunks from {len(chunk_files)} files...")
    
    for chunk_file in chunk_files:
        data = json.loads(chunk_file.read_text())
        
        for chunk_data in data["chunks"]:
            all_chunks.append({
                "text": chunk_data["text"],
                "metadata": chunk_data["metadata"],
                "id": f"{data['bill_id']}_chunk_{chunk_data['chunk_id']}"
            })
    
    print(f"Loaded {len(all_chunks)} total chunks")
    return all_chunks

def create_vector_database(chunks):
    """
    Create ChromaDB vector database with embeddings.
    
    Args:
        chunks: List of chunk dictionaries
    """
    # Initialize ChromaDB client
    client = chromadb.PersistentClient(path=str(DB_DIR))
    
    # Delete existing collection if it exists (for fresh start)
    try:
        client.delete_collection("ca_bills")
    except:
        pass
    
    embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"  
    )
    
    # Create collection
    collection = client.create_collection(
        name = "ca_bills",
        embedding_function = embedding_function,
        metadata = {"description": "California legislative bills"}
    )
    
    ids = [chunk["id"] for chunk in chunks]
    documents = [chunk["text"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]
    
    print(f"Adding {len(chunks)} chunks to database...")
    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )
    
    print(f"Vector database created with {len(chunks)} chunks")
    print(f"Saved to: {DB_DIR.absolute()}")
    
    return collection

def test_retrieval(collection):
    """
    Test the database with a sample query.
    
    Args:
        collection: ChromaDB collection
    """
    print()
    print("Testing Retrieval")
    
    query = "What are the main provisions of this bill?"
    print(f"Query: '{query}'")
    print()
    
    results = collection.query(
        query_texts=[query],
        n_results=3  
    )
    
    print("Top 3 Results:")
    print()
    
    for i, (doc, metadata, distance) in enumerate(zip(
        results['documents'][0],
        results['metadatas'][0],
        results['distances'][0]
    ), 1):
        print(f"{i}. Bill: {metadata['bill_id']} (Chunk {metadata['chunk_index']})")
        print(f"   Similarity: {1 - distance:.3f}")  
        print(f"   Text preview: {doc[:200]}...")
        print()

def main():
    """Build the vector database."""
    print("Building Vector Database")
    print()
    
    chunks = load_all_chunks()
    
    if not chunks:
        return
    
    collection = create_vector_database(chunks)
    
    # Test it
    test_retrieval(collection)
    
    print()
    print("Vector database ready!")

if __name__ == "__main__":
    main()