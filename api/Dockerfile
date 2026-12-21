FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY pyproject.toml *.schema.json base.yaml catalog.yaml rules.yaml ./
COPY src/ src/
RUN pip install --no-cache-dir ".[api]"
COPY examples/ /models/
COPY api/*.py api/
USER 65534:65534
EXPOSE 8000
HEALTHCHECK --interval=20s --timeout=4s --start-period=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=3)"
CMD ["uvicorn", "api.asgi:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2", "--no-proxy-headers"]
