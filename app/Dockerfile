FROM python:3.13-slim
WORKDIR /app
COPY main.py /app/
RUN pip install --no-cache-dir "psycopg[binary]"
ENV PYTHONUNBUFFERED=1
CMD ["python", "main.py"]
