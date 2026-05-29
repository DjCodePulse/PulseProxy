# pulseproxy/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the source code
COPY ./src ./src

# Expose the default port
EXPOSE 8000

# Run the application using Python path configuration
ENV PYTHONPATH=/app
CMD ["python", "src/proxy.py"]