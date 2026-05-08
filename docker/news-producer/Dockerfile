FROM python:3.10-slim-buster

LABEL service="slakenlp-news-producer"

WORKDIR /app

RUN echo 'Acquire::Retries "5";' > /etc/apt/apt.conf.d/80-retries && \
    echo 'Acquire::http::Timeout "30";' >> /etc/apt/apt.conf.d/80-retries && \
    apt-get update && apt-get install -y --no-install-recommends gcc && \
    rm -rf /var/lib/apt/lists/*

COPY docker/news-producer/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/producers/news_producer.py .
COPY data/financial_news_sample.csv .

CMD ["python", "-u", "news_producer.py"]
