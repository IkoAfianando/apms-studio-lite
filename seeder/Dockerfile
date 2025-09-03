FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY ../tools/seeder.py .
COPY ../ingestor/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy environment file if exists
COPY ../.env* ./

# Run seeder
CMD ["python", "seeder.py"]
