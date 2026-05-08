"""Experiment 3: Measure system throughput under load"""
import json
import time
from confluent_kafka import Producer, Consumer

KAFKA = '127.0.0.1:9092'

# Test different message rates
rates = [1, 5, 10, 20]  # messages per second
duration = 10  # seconds per test

print("📊 THROUGHPUT BENCHMARK\n")

for rate in rates:
    print(f"Testing at {rate} msg/sec for {duration}s...")
    
    producer = Producer({'bootstrap.servers': KAFKA, 'queue.buffering.max.messages': 100000})
    
    delay = 1.0 / rate
    sent = 0
    start = time.time()
    
    while time.time() - start < duration:
        msg = {
            'text': f'Throughput test message {sent}',
            'timestamp': time.time(),
            'source': 'throughput_test'
        }
        producer.produce('financial_news', value=json.dumps(msg))
        sent += 1
        time.sleep(delay)
    
    producer.flush()
    actual_rate = sent / duration
    
    # Count how many were processed
    time.sleep(2)  # Wait for processing
    
    consumer = Consumer({
        'bootstrap.servers': KAFKA,
        'group.id': f'throughput-test-{rate}',
        'auto.offset.reset': 'latest'
    })
    consumer.subscribe(['enriched_news'])
    
    processed = 0
    timeout = time.time() + 5
    while time.time() < timeout:
        msg = consumer.poll(0.5)
        if msg and not msg.error():
            processed += 1
    
    consumer.close()
    
    print(f"  Sent: {sent} msgs | Rate: {actual_rate:.1f}/sec | Processed: {processed} | Success: {processed/sent*100:.1f}%\n")

print("✅ Throughput test complete")
