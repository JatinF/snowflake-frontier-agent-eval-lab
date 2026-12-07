# Written for a future container run. This image was not built on the workstation.
FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir . && useradd --create-home --uid 65532 frontier
USER frontier
EXPOSE 8771
CMD ["python", "-m", "frontier_lab", "--host", "0.0.0.0", "--port", "8771"]
