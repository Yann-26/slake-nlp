"""Experiment 1: Measure end-to-end processing latency"""
import statistics
import json
import time
from confluent_kafka import Producer, Consumer
import numpy as np

KAFKA = '127.0.0.1:9092'
NUM_MESSAGES = 100

# Producer with timestamps
producer = Producer({'bootstrap.servers': KAFKA})
latencies = []

print(f"📤 Sending {NUM_MESSAGES} test messages...")

for i in range(NUM_MESSAGES):
    msg = {
        'id': f'test_{i}',
        'text': f'Test financial news message number {i} about market trends.',
        'sentiment_label': 'neutral',
        'timestamp': time.time(),  # T0: sent time
        'source': 'latency_test'
    }
    producer.produce('financial_news', value=json.dumps(msg))
    producer.poll(0)

producer.flush()
print("✅ Messages sent. Waiting for processing...\n")

# Consumer: measure when enriched message arrives
consumer = Consumer({
    'bootstrap.servers': KAFKA,
    'group.id': 'latency-test',
    'auto.offset.reset': 'latest'
})
consumer.subscribe(['enriched_news'])

received = 0
timeout = time.time() + 60  # 60 second timeout

while received < NUM_MESSAGES and time.time() < timeout:
    msg = consumer.poll(1.0)
    if msg and not msg.error():
        data = json.loads(msg.value())
        sent_time = data.get('timestamp', 0)
        received_time = time.time()
        latency = received_time - sent_time
        latencies.append(latency)
        received += 1
        
        if received % 20 == 0:
            print(f"  Received: {received}/{NUM_MESSAGES} | Latest latency: {latency:.3f}s")

consumer.close()

# Statistics
print("\n" + "=" * 50)
print("📊 LATENCY RESULTS")
print("=" * 50)
print(f"Messages processed: {len(latencies)}")
print(f"Mean latency:    {statistics.mean(latencies):.3f}s")
print(f"Median latency:  {statistics.median(latencies):.3f}s")
print(f"Min latency:     {min(latencies):.3f}s")
print(f"Max latency:     {max(latencies):.3f}s")
print(f"Std deviation:   {statistics.stdev(latencies):.3f}s")
print(f"P95 latency:     {np.percentile(latencies, 95):.3f}s")
print(f"P99 latency:     {np.percentile(latencies, 99):.3f}s")

# Save results
with open('data/experiments/latency_results.json', 'w') as f:
    json.dump({
        'num_messages': len(latencies),
        'mean': statistics.mean(latencies),
        'median': statistics.median(latencies),
        'min': min(latencies),
        'max': max(latencies),
        'std': statistics.stdev(latencies),
        'p95': float(np.percentile(latencies, 95)),
        'p99': float(np.percentile(latencies, 99)),
        'all_latencies': latencies
    }, f, indent=2)

print("\n💾 Results saved to data/experiments/latency_results.json")
