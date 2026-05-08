import streamlit as st
import pandas as pd
import numpy as np
import json
import time
import pickle
from datetime import datetime
from collections import deque
import plotly.graph_objects as go
from confluent_kafka import Consumer
from sentence_transformers import SentenceTransformer
import faiss

# --- CONFIG & STYLING ---
st.set_page_config(page_title="S-LakeNLP Pro", page_icon="⚡", layout="wide")

st.markdown(
    """
    <style>
    .stMetric { background-color: #1e2130; padding: 15px; border-radius: 10px; border: 1px solid #3e4251; }
    .news-card { padding: 10px; border-left: 5px solid #4CAF50; background: #0e1117; margin-bottom: 10px; }
    </style>
""",
    unsafe_allow_html=True,
)

KAFKA_CONFIG = {
    "bootstrap.servers": "127.0.0.1:9092",
    "group.id": "dashboard-v2",
    "auto.offset.reset": "latest",
}
SYMBOLS = ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN"]


# --- RESOURCE CACHING ---
@st.cache_resource
def load_nlp_assets():
    model = SentenceTransformer("all-MiniLM-L6-v2")
    try:
        index = faiss.read_index("data/vector_store/faiss_index.bin")
        with open("data/vector_store/documents.pkl", "rb") as f:
            docs = pickle.load(f)
        return model, index, docs
    except:  # noqa: E722
        return model, None, None


@st.cache_resource
def get_kafka_consumer():
    c = Consumer(KAFKA_CONFIG)
    c.subscribe(["stock_prices", "enriched_news"])
    return c


# --- STATE INITIALIZATION ---
for key, val in {
    "prices": {s: deque(maxlen=50) for s in SYMBOLS},
    "news": deque(maxlen=20),
    "counts": {"positive": 0, "negative": 0, "neutral": 0},
    "run": True,
}.items():
    if key not in st.session_state:
        st.session_state[key] = val


# --- DATA PROCESSING ---
def consume_data():
    consumer = get_kafka_consumer()
    # Poll multiple messages in one go to keep up with throughput
    msgs = consumer.consume(num_messages=50, timeout=0.1)
    for msg in msgs:
        if msg.error():
            continue
        data = json.loads(msg.value())
        topic = msg.topic()

        if topic == "stock_prices":
            sym = data.get("symbol", "UNK")
            if sym in st.session_state.prices:
                st.session_state.prices[sym].append(
                    {"ts": datetime.now(), "price": data.get("price", 0)}
                )
        elif topic == "enriched_news":
            sentiment = data.get("sentiment", "neutral")
            st.session_state.news.appendleft(
                {
                    "text": data.get("original_text", ""),
                    "sentiment": sentiment,
                    "score": data.get("sentiment_score", 0),
                }
            )
            st.session_state.counts[sentiment] += 1


# --- UI LAYOUT ---
st.title("⚡ S-LakeNLP Intelligence")

with st.sidebar:
    st.header("Settings")
    st.session_state.run = st.toggle("Live Updates", value=True)
    refresh_rate = st.slider("Refresh Rate (s)", 0.5, 5.0, 2.0)

    st.divider()
    st.header("🔍 Vector Search")
    query = st.text_input("Semantic Search:", placeholder="e.g. market volatility")

    if query:
        model, idx, docs = load_nlp_assets()
        if idx:
            emb = model.encode(query).reshape(1, -1)
            scores, indices = idx.search(emb / np.linalg.norm(emb), 3)
            for s, i in zip(scores[0], indices[0]):
                if i < len(docs):
                    d = docs[i]
                    color = "#2ecc71" if d["sentiment"] == "positive" else "#e74c3c"
                    st.markdown(
                        f"""
                        <div style="border-left: 3px solid {color}; padding-left:10px;">
                            <small>Score: {s:.2f}</small><br>
                            <b>{d["text"][:100]}...</b>
                        </div>
                    """,
                        unsafe_allow_html=True,
                    )
                    st.divider()

# Main Dashboard
col_main, col_news = st.columns([2, 1])

with col_main:
    # 1. Metrics Bar
    consume_data()  # Update state before rendering
    m1, m2, m3, m4 = st.columns(4)

    # Calculate Sentiment %
    total = sum(st.session_state.counts.values()) or 1
    pos_pct = (st.session_state.counts["positive"] / total) * 100

    m1.metric("Live Stocks", len(SYMBOLS))
    m2.metric(
        "Positivity",
        f"{pos_pct:.1f}%",
        delta=f"{st.session_state.counts['positive']} total",
    )
    m3.metric("Processed", total)
    m4.metric("K-Status", "Connected", delta_color="normal")

    # 2. Stock Chart
    st.subheader("📈 Real-time Market Data")
    selected = st.multiselect("Filter Symbols:", SYMBOLS, default=SYMBOLS[:3])

    fig = go.Figure()
    for s in selected:
        d = list(st.session_state.prices[s])
        if d:
            df = pd.DataFrame(d)
            fig.add_trace(
                go.Scatter(
                    x=df["ts"],
                    y=df["price"],
                    name=s,
                    mode="lines",
                    line=dict(width=3),
                    fill="tozeroy" if len(selected) == 1 else None,
                )
            )

    fig.update_layout(
        template="plotly_dark",
        height=450,
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig, use_container_width=True)

with col_news:
    st.subheader("📰 Sentiment Stream")

    # Sentiment Gauge
    gauge = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=pos_pct,
            domain={"x": [0, 1], "y": [0, 1]},
            title={"text": "Market Mood", "font": {"size": 18}},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#00ffcc"},
                "steps": [
                    {"range": [0, 40], "color": "#3e1c1c"},
                    {"range": [40, 70], "color": "#2b2d39"},
                    {"range": [70, 100], "color": "#1c3e2a"},
                ],
            },
        )
    )
    gauge.update_layout(
        height=250, margin=dict(l=10, r=10, t=40, b=10), paper_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(gauge, use_container_width=True)

    # News Feed
    for n in list(st.session_state.news)[:6]:
        icon = (
            "🟢"
            if n["sentiment"] == "positive"
            else "🔴"
            if n["sentiment"] == "negative"
            else "⚪"
        )
        st.markdown(
            f"""
            <div class="news-card">
                {icon} <b>{n["sentiment"].upper()}</b> ({n["score"]:.2f})<br>
                <small>{n["text"][:120]}...</small>
            </div>
        """,
            unsafe_allow_html=True,
        )

# --- AUTO-REFRESH LOOP ---
if st.session_state.run:
    time.sleep(refresh_rate)
    st.rerun()
