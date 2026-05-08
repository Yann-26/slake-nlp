FROM python:3.10-slim-buster

LABEL service="slakenlp-nlp-processor"

WORKDIR /app

RUN echo 'Acquire::Retries "5";' > /etc/apt/apt.conf.d/80-retries && \
    echo 'Acquire::http::Timeout "30";' >> /etc/apt/apt.conf.d/80-retries && \
    apt-get update && apt-get install -y --no-install-recommends gcc g++ && \
    rm -rf /var/lib/apt/lists/*

COPY docker/nlp-processor/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/processors/nlp_processor.py .

# Pre-download models
RUN python -c "from transformers import pipeline; pipeline('sentiment-analysis', model='ProsusAI/finbert')" && \
    python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

CMD ["python", "-u", "nlp_processor.py"]
