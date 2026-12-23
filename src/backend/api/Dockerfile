FROM python:3.12-slim
LABEL org.opencontainers.image.source="https://github.com/Endeavoury/ArchiYAML"
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY pyproject.toml LICENSE.md ./
COPY gh-pages/ gh-pages/
COPY src/contract/ src/contract/
COPY src/backend/archiyaml/ src/backend/archiyaml/
RUN python -m pip install --no-cache-dir --upgrade pip && \
    python -m pip install --no-cache-dir ".[api]"
RUN mkdir /models
COPY src/backend/api/*.py api/
USER 65534:65534
EXPOSE 8000
HEALTHCHECK --interval=20s --timeout=4s --start-period=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=3)"
CMD ["uvicorn", "api.asgi:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2", "--no-proxy-headers"]
