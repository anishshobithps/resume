FROM python:3.13-slim-trixie AS python-packages
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --no-compile --only-binary=:all: --target /opt/python -r /tmp/requirements.txt

FROM debian:trixie-slim AS java
ARG TIKA_VERSION=3.4.0
ARG TIKA_SHA512=023e7cd72f8e07a44e8dd49a168b5ae44ad9eaf1d4178319803c35057becad7b21f3cbcb35df5f7f5df1e111322c7a3bab077d122e5790d0c4ff7d6a30857e81
RUN apt-get update \
    && apt-get install -y --no-install-recommends binutils ca-certificates curl openjdk-21-jdk-headless
RUN curl -fsSL --retry 3 --create-dirs -o /opt/tika/tika-app.jar \
        "https://archive.apache.org/dist/tika/${TIKA_VERSION}/tika-app-${TIKA_VERSION}.jar" \
    && echo "${TIKA_SHA512}  /opt/tika/tika-app.jar" | sha512sum -c -
RUN jlink --output /opt/jre --strip-debug --no-man-pages --no-header-files --compress zip-6 \
        --add-modules java.desktop,java.instrument,java.management,java.naming,java.net.http,java.scripting,java.sql,java.xml.crypto,jdk.charsets,jdk.crypto.ec,jdk.unsupported,jdk.zipfs

FROM python:3.13-slim-trixie
RUN apt-get update \
    && apt-get install -y --no-install-recommends poppler-utils tesseract-ocr tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*
COPY --from=java /opt/jre /opt/jre
COPY --from=java /opt/tika /opt/tika
COPY --chmod=644 <<'EOF' /opt/tika/tika-config.xml
<?xml version="1.0" encoding="UTF-8"?>
<properties>
  <parsers>
    <parser class="org.apache.tika.parser.DefaultParser">
      <parser-exclude class="org.apache.tika.parser.pdf.PDFParser"/>
    </parser>
    <parser class="org.apache.tika.parser.pdf.PDFParser">
      <params>
        <param name="extractAnnotationText" type="bool">false</param>
        <param name="ocrStrategy" type="string">no_ocr</param>
      </params>
    </parser>
  </parsers>
</properties>
EOF
COPY --from=python-packages /opt/python /opt/python
COPY --chmod=644 engines_text.py /opt/engines_text.py
ENV PYTHONPATH=/opt/python PYTHONDONTWRITEBYTECODE=1 LANG=C.UTF-8 ORT_DISABLE_TELEMETRY=1
USER nobody
WORKDIR /tmp
ENTRYPOINT ["python3", "/opt/engines_text.py"]
CMD ["/in/resume.pdf"]
