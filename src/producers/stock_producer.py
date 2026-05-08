#!/usr/bin/env python3
"""S-LakeNLP Stock Producer - using confluent-kafka"""
import json
import time
import logging
from datetime import datetime
from confluent_kafka import Producer
import yfinance as yf

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

# Kafka config
conf = {'bootstrap.servers': 'localhost:9092'}
producer = Producer(conf)

def delivery_report(err, msg):
    if err:
        logger.error(f"Delivery failed: {err}")
    # else: logger.debug(f"Delivered to {msg.topic()}")

SYMBOLS = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN']
tickers = {s: yf.Ticker(s) for s in SYMBOLS}

logger.info(f"📈 Streaming real prices for {SYMBOLS}")
logger.info("Press Ctrl+C to stop\n")

try:
    while True:
        for symbol in SYMBOLS:
            try:
                hist = tickers[symbol].history(period="1d", interval="1m")
                if hist.empty:
                    continue
                latest = hist.iloc[-1]
                data = {
                    'symbol': symbol,
                    'timestamp': datetime.now().isoformat(),
                    'price': round(float(latest['Close']), 2),
                    'volume': int(latest['Volume']),
                    'open': round(float(latest['Open']), 2),
                    'high': round(float(latest['High']), 2),
                    'low': round(float(latest['Low']), 2)
                }
                
                producer.produce(
                    'stock_prices',
                    key=symbol,
                    value=json.dumps(data),
                    callback=delivery_report
                )
                logger.info(f"📊 {symbol}: ${data['price']:.2f}")
                
            except Exception as e:
                logger.error(f"❌ {symbol}: {e}")
        
        producer.poll(0)
        time.sleep(2)
        
except KeyboardInterrupt:
    logger.info("Stopping...")
    producer.flush()
