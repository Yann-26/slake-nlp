#!/usr/bin/env python3
"""S-LakeNLP News Producer - using confluent-kafka"""
import json
import time
import random
import csv
import logging
from confluent_kafka import Producer

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

conf = {'bootstrap.servers': 'localhost:9092'}
producer = Producer(conf)

# Load news
news_items = []
with open('data/financial_news_sample.csv', 'r') as f:
    for row in csv.DictReader(f):
        news_items.append(row)

emoji = {'positive': '🟢', 'negative': '🔴', 'neutral': '⚪'}
logger.info(f"📰 Streaming {len(news_items)} news items\n")

try:
    while True:
        for item in news_items:
            msg = {
                'id': f"news_{int(time.time()*1000)}_{random.randint(1000,9999)}",
                'text': item['text'],
                'sentiment_label': item['sentiment'],
                'timestamp': time.time()
            }
            producer.produce('financial_news', value=json.dumps(msg))
            logger.info(f"{emoji[item['sentiment']]} {item['text'][:70]}")
            time.sleep(random.uniform(0.5, 2.0))
        logger.info("--- Cycle restart ---")
except KeyboardInterrupt:
    logger.info("Stopping...")
    producer.flush()
