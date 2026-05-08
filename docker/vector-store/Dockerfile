FROM python:3.10-slim-buster

LABEL service="slakenlp-vector-store"

WORKDIR /app

RUN echo 'Acquire::Retries "5";' > /etc/apt/apt.conf.d/80-retries && \
    echo 'Acquire::http::Timeout "30";' >> /etc/apt/apt.conf.d/80-retries && \
    apt-get update && apt-get install -y --no-install-recommends gcc g++ libopenblas-dev && \
    rm -rf /var/lib/apt/lists/*

COPY docker/vector-store/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/storage/vector_store.py .
RUN mkdir -p /app/data/vector_store

CMD ["python", "-u", "vector_store.py"]
