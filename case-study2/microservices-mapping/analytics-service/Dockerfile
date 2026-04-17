FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set PYTHONPATH so Python can find 'app' module
ENV PYTHONPATH=/app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ✅ Copy ENTIRE app folder (including __init__.py)
COPY ./app ./app

# ✅ Run uvicorn with module path that matches PYTHONPATH
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]