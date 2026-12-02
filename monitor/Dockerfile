FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir "Flask>=3.1,<4" "psutil>=7,<8" "gunicorn>=23,<24"
COPY app.py ./
USER 10001
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
