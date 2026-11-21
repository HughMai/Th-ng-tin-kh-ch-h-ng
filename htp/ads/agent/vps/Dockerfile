FROM python:3.12-slim

WORKDIR /app
COPY intake.py .
ENV PYTHONUNBUFFERED=1 INBOX=/data/inbox TMP=/data/tmp
EXPOSE 8080
CMD ["python", "-I", "intake.py"]
