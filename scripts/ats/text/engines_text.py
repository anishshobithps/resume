import contextlib
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

TIMEOUT_SECONDS = 120
JAVA = "/opt/jre/bin/java"
TIKA_JAR = "/opt/tika/tika-app.jar"
TIKA_CONFIG = "/opt/tika/tika-config.xml"
OCR_DPI = "300"


def run(command):
    result = subprocess.run(command, capture_output=True, timeout=TIMEOUT_SECONDS)
    if result.returncode != 0:
        stderr = result.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(f"{command[0]} exited {result.returncode}: {stderr[-500:]}")
    return result.stdout.decode("utf-8")


def tika(pdf):
    java = [JAVA, "-XX:+UseSerialGC", "-XX:TieredStopAtLevel=1", "-jar", TIKA_JAR]
    documents = json.loads(run([*java, f"--config={TIKA_CONFIG}", "-J", "-T", pdf]))
    return documents[0]["X-TIKA:content"]


def opencats(pdf):
    return run(["pdftotext", "-layout", "-enc", "UTF-8", pdf, "-"])


def poppler(pdf):
    return run(["pdftotext", "-enc", "UTF-8", pdf, "-"])


def pdfminer(pdf):
    from pdfminer.high_level import extract_text

    return extract_text(pdf)


def pypdf(pdf):
    from pypdf import PdfReader

    return "\n".join(page.extract_text() for page in PdfReader(pdf).pages)


def pdfplumber(pdf):
    import pdfplumber

    with pdfplumber.open(pdf) as document:
        return "\n".join(page.extract_text() for page in document.pages)


def pymupdf(pdf):
    import pymupdf

    with pymupdf.open(pdf) as document:
        return "\n".join(page.get_text() for page in document)


def pdfium(pdf):
    import pypdfium2

    with pypdfium2.PdfDocument(pdf) as document:
        return "\n".join(page.get_textpage().get_text_range() for page in document)


def markitdown(pdf):
    from markitdown import MarkItDown

    return MarkItDown(enable_plugins=False).convert_local(pdf).text_content


def tesseract(pdf):
    with tempfile.TemporaryDirectory() as directory:
        run(["pdftoppm", "-r", OCR_DPI, "-png", pdf, f"{directory}/page"])
        images = sorted(Path(directory).glob("*.png"))
        return "\n".join(run(["tesseract", str(image), "-", "-l", "eng"]) for image in images)


ENGINES = (
    tika,
    opencats,
    poppler,
    pdfminer,
    pypdf,
    pdfplumber,
    pymupdf,
    pdfium,
    markitdown,
    tesseract,
)


def describe_error(error):
    return f"{type(error).__name__}: {error}"


def extract(engine, pdf):
    try:
        with contextlib.redirect_stdout(sys.stderr):
            return {"kind": "text", "text": engine(pdf)}
    except Exception as error:
        return {"kind": "error", "error": describe_error(error)}


def collect(future):
    try:
        return future.result()
    except Exception as error:
        return {"kind": "error", "error": describe_error(error)}


def extract_all(pdf):
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        futures = {engine.__name__: pool.submit(extract, engine, pdf) for engine in ENGINES}
        return {name: collect(future) for name, future in futures.items()}


if __name__ == "__main__":
    print(json.dumps(extract_all(sys.argv[1]), ensure_ascii=False))
