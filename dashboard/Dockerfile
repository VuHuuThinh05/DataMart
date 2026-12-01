FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .


RUN --mount=type=cache,target=/root/.cache/pip python -m pip install --timeout 300 --retries 10 -r requirements.txt

COPY app.py .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true", "--browser.gatherUsageStats=false"]