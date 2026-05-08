#!/bin/bash

cd ~/slakenlp

source venv/bin/activate

echo "Starting Stock Producer..."
python src/producers/stock_producer.py > logs_stock.txt 2>&1 &

sleep 2

echo "Starting News Producer..."
python src/producers/news_producer.py > logs_news.txt 2>&1 &

sleep 2

echo "Starting NLP Processor..."
python src/processors/nlp_processor.py > logs_nlp.txt 2>&1 &

sleep 2

echo "Starting Vector Store..."
python src/storage/vector_store.py > logs_vector.txt 2>&1 &

sleep 2

echo "Starting Streamlit Dashboard..."
streamlit run src/dashboard/app.py > logs_dashboard.txt 2>&1 &

echo ""
echo "=================================="
echo "S-LakeNLP Pipeline Started"
echo "Dashboard: http://localhost:8501"
echo "=================================="