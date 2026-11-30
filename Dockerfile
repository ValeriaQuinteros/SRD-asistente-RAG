FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN addgroup --system srdgroup \
    && adduser --system --ingroup srdgroup srduser

COPY rag_service/requirements.txt ./rag_service/requirements.txt

RUN python -m pip install --upgrade pip \
    && python -m pip install -r ./rag_service/requirements.txt

COPY rag_service ./rag_service
COPY model ./model

RUN mkdir -p /app/rag_service/evidence/runtime \
    && chown -R srduser:srdgroup /app

USER srduser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

CMD ["python", "-m", "uvicorn", "rag_service.src.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]