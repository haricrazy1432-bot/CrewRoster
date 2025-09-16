FROM python:3.11

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install Python deps only
COPY requirements.txt .
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install fastapi uvicorn requests  # extra deps for mcp_server.py

# Copy app code
COPY . .

EXPOSE 3978 5000

# Run both services in background using shell
CMD sh -c "python app.py & uvicorn mcp_server:app --host 0.0.0.0 --port 5000"
