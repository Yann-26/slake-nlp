#!/usr/bin/env python3
"""
S-LakeNLP Semantic Search Demo
- Loads FAISS index
- Performs semantic queries
- Shows results with sentiment
"""
import sys, pickle
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

def load_vector_store(path='data/vector_store'):
    """Load saved index and documents"""
    index = faiss.read_index(f'{path}/faiss_index.bin')
    with open(f'{path}/documents.pkl', 'rb') as f:
        documents = pickle.load(f)
    return index, documents

def search(query, index, documents, model, k=5):
    """Search for similar documents"""
    # Encode query
    query_emb = model.encode(query)
    query_emb = query_emb / np.linalg.norm(query_emb)
    
    # Search
    scores, indices = index.search(query_emb.reshape(1, -1), k)
    
    # Format results
    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < len(documents):
            doc = documents[idx]
            results.append({
                'text': doc['text'],
                'sentiment': doc['sentiment'],
                'score': doc['score'],
                'similarity': float(score)
            })
    return results

if __name__ == "__main__":
    print("=" * 60)
    print("🔍 S-LakeNLP Semantic Search")
    print("=" * 60)
    
    # Load model and data
    print("\n📥 Loading embedding model...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    print("📂 Loading vector store...")
    try:
        index, documents = load_vector_store()
        print(f"✅ Loaded {len(documents)} documents\n")
    except FileNotFoundError:
        print("❌ No saved vector store found!")
        print("   Run the vector store consumer first to index some data.")
        sys.exit(1)
    
    # Example queries
    queries = [
        "Company profits and revenue growth",
        "Stock market decline and losses",
        "Regulatory actions and investigations",
        "New product launches and innovation",
        "Economic conditions and interest rates",
    ]
    
    emoji = {'positive': '🟢', 'negative': '🔴', 'neutral': '⚪'}
    
    for query in queries:
        print(f"\n🔎 Query: \"{query}\"")
        print("-" * 50)
        
        results = search(query, index, documents, model, k=3)
        
        for i, r in enumerate(results, 1):
            e = emoji.get(r['sentiment'], '⚪')
            print(f"  {i}. {e} [{r['sentiment']} | sim: {r['similarity']:.3f}]")
            print(f"     \"{r['text']}\"")
    
    print("\n" + "=" * 60)
    print("✅ Semantic search demo complete!")
