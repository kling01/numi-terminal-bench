FROM python:3.11.9-slim-bookworm@sha256:8fb099199b9f2d70342674bd9dbccd3ed03a258f26bbd1d556822c6dfc60c317
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates imagemagick && rm -rf /var/lib/apt/lists/*
RUN python -m pip install --no-cache-dir pillow==12.0.0 requests==2.32.5 beautifulsoup4==4.14.2
RUN python -c "import PIL, requests, bs4; assert PIL.__version__ == '12.0.0'" && curl --version >/dev/null && convert -version >/dev/null && identify -version >/dev/null
WORKDIR /app
COPY materials/ /app/materials/
COPY assets/ /app/assets/
RUN mkdir -p /app/output
RUN test -f "/app/assets/specimen_1.jpg"
RUN test -f "/app/assets/specimen_2.jpg"
