FROM python:3.10-slim-buster

LABEL service="slakenlp-stock-producer"

WORKDIR /app

# Configure apt for retries and different mirror
RUN echo 'Acquire::Retries "5";' > /etc/apt/apt.conf.d/80-retries && \
    echo 'Acquire::http::Timeout "30";' >> /etc/apt/apt.conf.d/80-retries && \
    apt-get update && apt-get install -y --no-install-recommends gcc && \
    rm -rf /var/lib/apt/lists/*

COPY docker/stock-producer/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/producers/stock_producer.py .

CMD ["python", "-u", "stock_producer.py"]
