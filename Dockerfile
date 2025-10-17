FROM python:3.11-slim

# Install system dependencies yang dibutuhkan
RUN apt-get update && apt-get install -y \
    gcc \
    portaudio19-dev \
    libasound2 \
    libasound2-dev \
    alsa-utils \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy semua file
COPY . /app

# Install Python dependencies
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# Jalankan program
CMD ["python", "main.py"]
