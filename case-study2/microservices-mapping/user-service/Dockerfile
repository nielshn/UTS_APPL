FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Copy the whole service directory into the image. The project places service files
# (main.py, models.py, etc.) at the repository root of `user-service`, not under
# an `app/` subfolder, so copy the current directory contents instead of `./app`.
COPY . .
# Start uvicorn pointing at the local module `main:app` (matches `main.py` in the
# service root).
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]