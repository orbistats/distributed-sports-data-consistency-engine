FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN python -m unittest discover -s tests -t .
CMD ["sh", "-c", "python -m consistency_engine --dir /tmp/data load samples/synthetic_messages.json && python -m consistency_engine --dir /tmp/data repair && python examples/partition_demo.py && python -m consistency_engine --dir /tmp/data audit"]
