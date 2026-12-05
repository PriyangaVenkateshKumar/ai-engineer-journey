# Same pattern as a Node app: small base image, install deps first (cached layer), copy code, run as non-root.
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY briefme ./briefme
RUN useradd --create-home app && chown -R app /app
USER app
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/healthz')"
# OPENAI_API_KEY comes from the environment at run time (docker run -e / a K8s Secret), never baked in.
CMD ["uvicorn", "briefme.api:app", "--host", "0.0.0.0", "--port", "8000"]
