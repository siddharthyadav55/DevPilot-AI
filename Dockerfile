FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 HF_HOME=/models
WORKDIR /app
# CPU-only PyTorch keeps the image about 2 GB smaller.
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Download the embedding model now, so starting the container needs no internet.
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
COPY . .
RUN useradd --create-home app && chown -R app /app /models
USER app
EXPOSE 8000
# One worker on purpose: login limits are counted in memory.
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*'"]
