FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose ports
EXPOSE 5000

# Set environment variable placeholder
ENV GEMINI_API_KEY=""

# Run the application
CMD ["python", "proxy_server.py"]
