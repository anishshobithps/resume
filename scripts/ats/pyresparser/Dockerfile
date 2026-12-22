# syntax=docker/dockerfile:1.7
FROM python:3.7-slim-bookworm@sha256:b53f496ca43e5af6994f8e316cf03af31050bf7944e0e4a308ad86c001cf028b AS build
ADD https://github.com/OmkarPathak/pyresparser.git#a66f25b583f2dd8dbd18f419321eed57b04a006e /src
ADD --checksum=sha256:48c0e52d8b52546e827f53761fb30300c0ab94f70660d28bd65ba0a86270946b https://raw.githubusercontent.com/nltk/nltk_data/550b6625bcef1f2abff2ff770a5a0d272c9c6b2a/packages/corpora/stopwords.zip /tmp/stopwords.zip
COPY requirements.txt /build/requirements.txt
RUN pip install --no-cache-dir --no-deps --root-user-action=ignore --target /deps -r /build/requirements.txt \
 && find /deps -type d -name tests -prune -exec rm -rf {} + \
 && mkdir -p /app /nltk_data/corpora \
 && python -m zipfile -e /tmp/stopwords.zip /nltk_data/corpora \
 && cp -r /src/pyresparser /src/LICENSE /app/ \
 && rm /app/pyresparser/traindata.json /app/pyresparser/custom_t.py /app/pyresparser/custom_train.py

FROM python:3.7-slim-bookworm@sha256:b53f496ca43e5af6994f8e316cf03af31050bf7944e0e4a308ad86c001cf028b
RUN useradd --create-home --uid 10001 bench
COPY --from=build /deps /deps
COPY --from=build /nltk_data /usr/share/nltk_data
COPY --from=build /app /app
COPY run.py /app/run.py
ENV PYTHONPATH=/deps PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8
USER bench
WORKDIR /app
ENTRYPOINT ["python", "run.py"]
CMD ["/in/resume.pdf"]
