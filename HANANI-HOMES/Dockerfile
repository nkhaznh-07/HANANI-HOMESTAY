FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
COPY migrations migrations
COPY scripts scripts
RUN useradd --create-home hanani && mkdir -p /app/data && chown -R hanani:hanani /app
USER hanani
EXPOSE 8000
CMD ["python","-m","uvicorn","app.asgi:app","--host","0.0.0.0","--port","8000"]
