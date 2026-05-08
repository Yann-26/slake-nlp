#!/usr/bin/env python3
"""
S-LakeNLP Vector Store
- Consumes enriched news from Kafka
- Stores embeddings in FAISS index
- Provides semantic search capability
"""
import json, time, logging, pickle
from confluent_kafka import Consumer
import numpy as np
import faiss

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

class VectorStore:
    def __init__(self, dim=384):
        """Initialize FAISS index for cosine similarity"""
        self.dim = dim
        
        # FAISS index with inner product (cosine similarity on normalized vectors)
        self.index = faiss.IndexFlatIP(dim)  # IP = Inner Product for cosine sim
        
        # Store metadata (text, sentiment, etc.) for retrieval
        self.documents = []
        self.embeddings = []
        
        # Kafka consumer for enriched news
        conf = {
            'bootstrap.servers': 'localhost:9092',
            'group.id': 'vector-store-group',
            'auto.offset.reset': 'earliest'
        }
        self.consumer = Consumer(conf)
        self.consumer.subscribe(['enriched_news'])
        
        logger.info(f"✅ Vector Store initialized (dim={dim})")
    
    def add_document(self, enriched_data):
        """Add a document with its embedding to the index"""
        # Extract embedding and normalize for cosine similarity
        emb = np.array(enriched_data['embedding'], dtype=np.float32)
        
        # Normalize (for cosine similarity via inner product)
        norm = np.linalg.norm(emb)
        if norm > 0:
            emb = emb / norm
        
        # Add to FAISS index
        self.index.add(emb.reshape(1, -1))
        
        # Store metadata
        self.documents.append({
            'id': enriched_data.get('id'),
            'text': enriched_data.get('original_text'),
            'sentiment': enriched_data.get('sentiment'),
            'score': enriched_data.get('sentiment_score'),
            'timestamp': enriched_data.get('timestamp')
        })
        
        self.embeddings.append(emb)
        
        return len(self.documents) - 1  # Return document index
    
    def search(self, query_text, k=5, model=None):
        """Search for similar documents using the embedding model"""
        if model is None:
            raise ValueError("Need embedding model for search")
        
        # Generate query embedding
        query_emb = model.encode(query_text)
        query_emb = query_emb / np.linalg.norm(query_emb)  # Normalize
        
        # Search FAISS index
        scores, indices = self.index.search(query_emb.reshape(1, -1), k)
        
        # Return results
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.documents):
                results.append({
                    'document': self.documents[idx],
                    'similarity_score': float(score),
                    'index': int(idx)
                })
        
        return results
    
    def get_stats(self):
        """Get index statistics"""
        return {
            'total_documents': len(self.documents),
            'index_size': self.index.ntotal,
            'dimension': self.dim
        }
    
    def save(self, path='data/vector_store'):
        """Save FAISS index and metadata to disk"""
        import os
        os.makedirs(path, exist_ok=True)
        
        # Save FAISS index
        faiss.write_index(self.index, f'{path}/faiss_index.bin')
        
        # Save documents
        with open(f'{path}/documents.pkl', 'wb') as f:
            pickle.dump(self.documents, f)
        
        logger.info(f"💾 Saved {len(self.documents)} documents to {path}/")
    
    def load(self, path='data/vector_store'):
        """Load FAISS index and metadata from disk"""
        # Load FAISS index
        self.index = faiss.read_index(f'{path}/faiss_index.bin')
        
        # Load documents
        with open(f'{path}/documents.pkl', 'rb') as f:
            self.documents = pickle.load(f)
        
        logger.info(f"📂 Loaded {len(self.documents)} documents from {path}/")
    
    def run(self):
        """Continuously consume and index enriched news"""
        logger.info("🔄 Listening for enriched news...\n")
        
        try:
            while True:
                msg = self.consumer.poll(1.0)
                if msg is None:
                    continue
                if msg.error():
                    continue
                
                # Parse enriched data
                data = json.loads(msg.value())
                
                # Add to vector store
                doc_idx = self.add_document(data)
                
                # Log
                sentiment = data.get('sentiment', 'unknown')
                text = data.get('original_text', '')[:50]
                emoji = {'positive': '🟢', 'negative': '🔴', 'neutral': '⚪'}
                
                if doc_idx % 5 == 0:  # Log every 5th to reduce noise
                    logger.info(
                        f"{emoji.get(sentiment, '⚪')} Indexed [{doc_idx:4d}]: "
                        f"'{text}...' (Total: {self.index.ntotal})"
                    )
                
                # Auto-save every 50 documents
                if doc_idx > 0 and doc_idx % 50 == 0:
                    self.save()
        
        except KeyboardInterrupt:
            logger.info("\n🛑 Shutting down vector store...")
            self.save()
            self.consumer.close()
            logger.info(f"📊 Final: {len(self.documents)} documents indexed")


if __name__ == "__main__":
    store = VectorStore(dim=384)
    store.run()
