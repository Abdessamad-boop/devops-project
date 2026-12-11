FROM python:3.13-slim

WORKDIR /app

# eerst enkel de requirements, zodat Docker deze laag kan hergebruiken
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY templates/ templates/

# niet als root draaien
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app:app"]
