FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
	PYTHONUNBUFFERED=1

RUN uv pip install --system \
	jupyterlab \
	numpy \
	pandas \
	matplotlib \
	seaborn \
	scikit-learn

COPY . .

EXPOSE 8000

CMD ["uv", "run", "--env-file", ".env.example", "uvicorn", "api:app", "--reload", "--host", "127.0.0.1", "--port", "8000"]
