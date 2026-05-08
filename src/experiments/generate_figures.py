#!/usr/bin/env python3
"""Generate publication-quality figures for thesis"""
import json
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("whitegrid")
plt.rcParams.update({'font.size': 12, 'figure.dpi': 150})

# Figure 1: Latency Distribution
try:
    with open('data/experiments/latency_results.json') as f:
        lat_data = json.load(f)
    
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    # Histogram
    axes[0].hist(lat_data['all_latencies'], bins=20, color='steelblue', edgecolor='white')
    axes[0].axvline(lat_data['mean'], color='red', linestyle='--', label=f"Mean: {lat_data['mean']:.3f}s")
    axes[0].axvline(lat_data['p95'], color='orange', linestyle='--', label=f"P95: {lat_data['p95']:.3f}s")
    axes[0].set_xlabel('Latency (seconds)')
    axes[0].set_ylabel('Frequency')
    axes[0].set_title('End-to-End Processing Latency Distribution')
    axes[0].legend()
    
    # Box plot
    axes[1].boxplot(lat_data['all_latencies'], vert=True)
    axes[1].set_ylabel('Latency (seconds)')
    axes[1].set_title('Latency Box Plot')
    axes[1].set_xticklabels(['S-LakeNLP'])
    
    plt.tight_layout()
    plt.savefig('data/experiments/fig1_latency.png', bbox_inches='tight')
    print("✅ Figure 1: Latency saved")
except FileNotFoundError:
    print("⚠️  Run latency_test.py first")

# Figure 2: Sentiment Confusion Matrix
try:
    with open('data/experiments/sentiment_results.json') as f:
        sent_data = json.load(f)
    
    # Create confusion matrix manually from results
    from sklearn.metrics import confusion_matrix
    y_true = [r['true'] for r in sent_data['detailed_results']]
    y_pred = [r['predicted'] for r in sent_data['detailed_results']]
    cm = confusion_matrix(y_true, y_pred, labels=['positive', 'negative', 'neutral'])
    
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=['Positive', 'Negative', 'Neutral'],
                yticklabels=['Positive', 'Negative', 'Neutral'])
    ax.set_xlabel('Predicted')
    ax.set_ylabel('True')
    ax.set_title(f'FinBERT Sentiment Confusion Matrix (Acc: {sent_data["accuracy"]:.2%})')
    
    plt.tight_layout()
    plt.savefig('data/experiments/fig2_confusion_matrix.png', bbox_inches='tight')
    print("✅ Figure 2: Confusion Matrix saved")
except FileNotFoundError:
    print("⚠️  Run sentiment_accuracy.py first")

# Figure 3: Architecture Diagram placeholder
fig, ax = plt.subplots(figsize=(12, 6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis('off')

# Draw architecture boxes
boxes = [
    (0.5, 4, 'Stock\nProducer', '#FF6B6B'),
    (0.5, 1, 'News\nProducer', '#4ECDC4'),
    (3, 2.5, 'Kafka\nStreaming', '#FFEAA7'),
    (5.5, 2.5, 'NLP Processor\n(FinBERT + Embed)', '#45B7D1'),
    (8, 2.5, 'Vector Store\n(FAISS)', '#96CEB4'),
    (10, 2.5, 'Dashboard\n(Streamlit)', '#DDA0DD'),
]

for x, y, label, color in boxes:
    ax.add_patch(plt.Rectangle((x-0.8, y-0.5), 1.6, 1, fill=True, color=color, alpha=0.7, ec='black'))
    ax.text(x, y, label, ha='center', va='center', fontsize=10, fontweight='bold')

# Add arrows
arrows = [(2.3, 4, 2.2, 3), (2.3, 1, 2.2, 2), (4.6, 2.5, 4.7, 2.5), (7.1, 2.5, 7.2, 2.5)]
for x1, y1, x2, y2 in arrows:
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', lw=2, color='gray'))

ax.set_title('S-LakeNLP Architecture', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.savefig('data/experiments/fig3_architecture.png', bbox_inches='tight')
print("✅ Figure 3: Architecture saved")

print("\n🎉 All figures generated in data/experiments/")
