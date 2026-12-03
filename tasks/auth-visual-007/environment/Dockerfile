FROM python:3.11.9-slim-bookworm@sha256:8fb099199b9f2d70342674bd9dbccd3ed03a258f26bbd1d556822c6dfc60c317
WORKDIR /app
COPY materials/ /app/materials/
COPY assets/ /app/assets/
RUN mkdir -p /app/output
RUN test -f "/app/assets/a_side_1.jpg"
RUN test -f "/app/assets/a_side_2.jpg"
RUN test -f "/app/assets/b_side_1.jpg"
RUN test -f "/app/assets/b_side_2.jpg"
