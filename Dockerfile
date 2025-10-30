FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt && playwright install --with-deps

COPY . .

ENV PYTHONPATH=/app

CMD ["pytest", "--maxfail=1", "--disable-warnings"]
