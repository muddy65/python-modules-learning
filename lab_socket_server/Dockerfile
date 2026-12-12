FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    HOST=0.0.0.0 \
    PORT=9009 \
    LOG_DIR=/var/log/lab_socket

WORKDIR /app

RUN mkdir -p /var/log/lab_socket

COPY server.py /app/server.py

EXPOSE 9009

CMD ["python", "/app/server.py"]
