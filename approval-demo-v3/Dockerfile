FROM python:3.12-slim
WORKDIR /app
COPY requirements.lock pyproject.toml ./
RUN pip install --no-cache-dir -r requirements.lock
COPY atliq.toml ./
COPY spec ./spec
COPY src ./src
ENV PYTHONPATH=/app/src PYTHONUNBUFFERED=1
# The runner speaks newline-delimited JSON on stdin/stdout, one request per process (see the SDK docs).
CMD ["python", "-m", "atliq.runner", "--manifest", "atliq.toml"]
