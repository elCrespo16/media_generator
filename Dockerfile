FROM python:3.13-slim

COPY requirements.txt /build/requirements.txt

RUN pip install --no-cache-dir -r /build/requirements.txt

WORKDIR /code

COPY . /code

# Default to non-interactive mode - set PROJECT_NAME env var when running
ENV PROJECT_NAME=""

CMD python main.py