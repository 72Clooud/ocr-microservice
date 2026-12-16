import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

os.environ.setdefault("MINIO_ROOT_USER", "test-user")
os.environ.setdefault("MINIO_ROOT_PASSWORD", "test-password")
os.environ.setdefault("MINIO_INTERNAL_ENDPOINT", "http://minio:9000")
os.environ.setdefault("MINIO_EXTERNAL_URL", "http://localhost:9000")
os.environ.setdefault("BUCKET_NAME", "test-bucket")
os.environ.setdefault("OLLAMA_HOST", "http://ollama:11434")
os.environ.setdefault("LLM_API_BASE_URL", "http://test-llm:8080/v1")
os.environ.setdefault("REDIS_PASSWORD", "test-redis-password")
os.environ.setdefault("POSTGRES_PASSWORD", "test-postgres-password")
os.environ.setdefault("JWT_SECRET_KEY", "dGVzdC1qd3Qtc2VjcmV0LWtleS10ZXN0LWp3dC1zZWNyZXQta2V5")
os.environ.setdefault("OCR_API_KEY", "test-ocr-api-key")
os.environ.setdefault("LLM_API_KEY", "test-llm-api-key")
