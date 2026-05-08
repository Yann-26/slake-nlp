#!/usr/bin/env python3
"""
S-LakeNLP Core Processor
- Consumes financial news from Kafka
- Runs FinBERT sentiment analysis
- Generates embeddings
- Publishes enriched data back to Kafka
"""
import json
import time
import logging
from confluent_kafka import Consumer, Producer
from transformers import pipeline
from sentence_transformers import SentenceTransformer

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

class SakeNLPProcessor:
    def __init__(self):
        """Initialize NLP models and Kafka connections"""
        logger.info("🚀 Initializing S-LakeNLP Processor...")
        
        # Load NLP models
        logger.info("📥 Loading FinBERT sentiment model...")
        self.sentiment_pipeline = pipeline(
            "sentiment-analysis",
            model="ProsusAI/finbert",
            max_length=512,
            truncation=True
        )
        
        logger.info("📥 Loading embedding model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Kafka consumer
        consumer_conf = {
            'bootstrap.servers': 'localhost:9092',
            'group.id': 'nlp-processor-group',
            'auto.offset.reset': 'earliest',
            'enable.auto.commit': True
        }
        self.consumer = Consumer(consumer_conf)
        self.consumer.subscribe(['financial_news'])
        
        # Kafka producer for enriched data
        producer_conf = {'bootstrap.servers': 'localhost:9092'}
        self.producer = Producer(producer_conf)
        
        # Statistics
        self.processed_count = 0
        self.start_time = time.time()
        
        logger.info("✅ S-LakeNLP Processor ready!\n")
    
    def process_news(self, news_data):
        """Process a single news item: sentiment + embedding"""
        text = news_data.get('text', '')
        
        # 1. Sentiment Analysis
        sentiment_result = self.sentiment_pipeline(text[:512])[0]
        
        # 2. Generate Embedding
        embedding = self.embedding_model.encode(text)
        embedding_list = embedding.tolist()  # Convert numpy array to list for JSON
        
        # 3. Build enriched message
        enriched = {
            'id': news_data.get('id'),
            'original_text': text,
            'sentiment': sentiment_result['label'],
            'sentiment_score': round(float(sentiment_result['score']), 4),
            'embedding': embedding_list,
            'embedding_dim': len(embedding_list),
            'timestamp': news_data.get('timestamp'),
            'processed_at': time.time()
        }
        
        return enriched
    
    def run(self):
        """Main processing loop"""
        logger.info("🔄 Starting real-time processing...\n")
        
        try:
            while True:
                msg = self.consumer.poll(1.0)
                
                if msg is None:
                    continue
                if msg.error():
                    logger.error(f"Consumer error: {msg.error()}")
                    continue
                
                # Parse news
                news_data = json.loads(msg.value())
                
                # Process with NLP
                enriched = self.process_news(news_data)
                
                # Publish to enriched_news topic
                self.producer.produce(
                    'enriched_news',
                    key=enriched['id'],
                    value=json.dumps(enriched)
                )
                self.producer.poll(0)
                
                # Update stats
                self.processed_count += 1
                
                # Pretty log output
                emoji = {'positive': '🟢', 'negative': '🔴', 'neutral': '⚪'}
                sentiment = enriched['sentiment']
                score = enriched['sentiment_score']
                text_preview = enriched['original_text'][:60]
                
                logger.info(
                    f"{emoji.get(sentiment, '⚪')} [{sentiment.upper():8s} | {score:.2f}] "
                    f"{text_preview}..."
                )
                
                # Stats every 10 messages
                if self.processed_count % 10 == 0:
                    elapsed = time.time() - self.start_time
                    rate = self.processed_count / elapsed
                    logger.info(
                        f"📊 Stats: {self.processed_count} processed | "
                        f"{rate:.1f} msg/sec | "
                        f"Elapsed: {elapsed:.0f}s\n"
                    )
        
        except KeyboardInterrupt:
            logger.info("\n🛑 Shutting down...")
        finally:
            self.print_final_stats()
            self.consumer.close()
    
    def print_final_stats(self):
        """Print processing summary"""
        elapsed = time.time() - self.start_time
        rate = self.processed_count / elapsed if elapsed > 0 else 0
        logger.info("=" * 50)
        logger.info("📊 FINAL STATISTICS")
        logger.info(f"   Total processed: {self.processed_count}")
        logger.info(f"   Time elapsed: {elapsed:.1f}s")
        logger.info(f"   Rate: {rate:.2f} msg/sec")
        logger.info("=" * 50)


if __name__ == "__main__":
    processor = SakeNLPProcessor()
    processor.run()
