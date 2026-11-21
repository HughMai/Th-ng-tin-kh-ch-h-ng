FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py .
COPY static static

EXPOSE 8000

# Behind Caddy: trust its X-Forwarded-Proto so login cookies are marked Secure.
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000", "--forwarded-allow-ips", "*"]
