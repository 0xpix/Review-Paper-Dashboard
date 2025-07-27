# Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies (if needed, e.g., for geopandas, rasterio, etc.)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        g++ \
        gcc \
        libgdal-dev \
        libproj-dev \
        libgeos-dev \
        libgl1 \
        && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

EXPOSE 8080

CMD ["python", "src/run.py"]
