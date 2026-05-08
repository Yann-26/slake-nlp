"""Experiment 2: Measure FinBERT sentiment accuracy on labeled data"""
import json
from transformers import pipeline
from sklearn.metrics import classification_report, accuracy_score
import csv

print("📥 Loading FinBERT...")
sentiment = pipeline("sentiment-analysis", model="ProsusAI/finbert", max_length=512, truncation=True)

# Load labeled test data
test_data = []
with open('data/financial_news_sample.csv', 'r') as f:
    for row in csv.DictReader(f):
        test_data.append(row)

print(f"📊 Testing on {len(test_data)} labeled samples\n")

y_true = []
y_pred = []
results = []

for item in test_data:
    text = item['text']
    true_label = item['sentiment']
    
    result = sentiment(text[:512])[0]
    pred_label = result['label']
    
    y_true.append(true_label)
    y_pred.append(pred_label)
    
    correct = '✅' if true_label == pred_label else '❌'
    results.append({
        'text': text[:60],
        'true': true_label,
        'predicted': pred_label,
        'confidence': result['score'],
        'correct': true_label == pred_label
    })
    print(f"{correct} True: {true_label:8s} | Pred: {pred_label:8s} | Conf: {result['score']:.3f} | {text[:50]}...")
# Metrics
print("\n" + "=" * 50)
print("📊 SENTIMENT ACCURACY RESULTS")
print("=" * 50)
print(f"\nAccuracy: {accuracy_score(y_true, y_pred):.2%}")
print("\nClassification Report:")
print(classification_report(y_true, y_pred, labels=['positive', 'negative', 'neutral']))
print(classification_report(y_true, y_pred, labels=['positive', 'negative', 'neutral']))

# Save
with open('data/experiments/sentiment_results.json', 'w') as f:
    json.dump({
        'accuracy': accuracy_score(y_true, y_pred),
        'classification_report': classification_report(y_true, y_pred, output_dict=True),
        'detailed_results': results
    }, f, indent=2)
    
print("\n💾 Saved to data/experiments/sentiment_results.json")
