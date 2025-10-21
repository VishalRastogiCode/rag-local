FROM python:3.11-slim

# System deps for psycopg2 and PyMuPDF
RUN apt-get update && apt-get install -y build-essential libffi-dev libjpeg62-turbo-dev zlib1g-dev libsystemd-dev     && rm -rf /var/lib/apt/lists/*

WORKDIR /srv/app
COPY requirements.txt /srv/app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . /srv/app
ENV PYTHONUNBUFFERED=1
