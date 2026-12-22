<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/banner-dark.svg"/>
    <img alt="Résumé as code, by Anish Shobith P S. A two-colour print shows a résumé pulled apart into three layers: the printed page, a sheet of metadata, and a green sheet of open data." src=".github/banner-light.svg" width="100%"/>
  </picture>
</p>

<p align="center">
  <a href="https://github.com/anishshobithps/resume/releases/latest/download/Anish_Shobith_P_S_Resume.pdf">Download the PDF</a> /
  <a href="https://anishshobithps.com/resume">View it online</a> /
  <a href="https://anishshobithps.com/blog/making-my-resume-machine-readable">Read the write-up</a> /
  <a href="https://github.com/anishshobithps/resume/releases">Releases</a>
</p>

My résumé, written in LaTeX and treated like a small software project: versioned, built in Docker, tested in CI, and released as a PDF.

It started with a PDF viewer showing "resume" in its title bar instead of my name. That led to a bigger question: how much of a résumé can a machine actually understand? The [write-up](https://anishshobithps.com/blog/making-my-resume-machine-readable) has the full story.

## What's in here

- A single-page résumé with titles, authorship, keywords, and licensing stored as XMP metadata.
- [Schema.org](https://schema.org) and [JSON Resume](https://jsonresume.org) data embedded in the PDF as standard attachments.
- Short branded links that parsers still read as the real GitHub and LinkedIn addresses.
- A test that runs 16 open source resume parsers and text engines on every change, and blocks the release if any of them reads less than before.

## Which PDF to use

Every [release](https://github.com/anishshobithps/resume/releases/latest) has two files showing the same page.

| File | Embedded data | Use it for |
| --- | --- | --- |
| `Anish_Shobith_P_S_Resume.pdf` | Yes | Reading, sharing, and trying out the metadata |
| `Anish_Shobith_P_S_Resume_ATS.pdf` | No | Uploading to job portals |

Job portals get their own copy because [Apache Tika](https://tika.apache.org) adds attached files to the page text by default, so an ATS built on it can mix raw JSON into the résumé.

---

## Quick start

You need [Docker](https://docs.docker.com/get-docker/). The checks also use Python 3.10+ and [Poppler](https://poppler.freedesktop.org/).

```sh
git clone https://github.com/anishshobithps/resume.git
cd resume
docker build --platform=linux/amd64 --provenance=false -t latex-builder .docker
scripts/build.sh
```

Both PDFs land in the project folder. To compile one file by hand:

```sh
docker run --rm --platform=linux/amd64 -v "$(pwd):/data" \
  latex-builder -jobname="Anish_Shobith_P_S_Resume" main.tex
```

> [!NOTE]
> The image is amd64 only, so keep `--platform=linux/amd64` on Apple Silicon.
> `--provenance=false` stops Buildx from adding a manifest that `docker run`
> can't find locally.

## Make it yours

| To change | Edit |
| --- | --- |
| Content | [`sections/`](sections) |
| Layout, fonts, and macros | [`formatting.sty`](formatting.sty) |
| PDF metadata | [`main.tex`](main.tex) |
| Embedded data | [`resume.json`](resume.json) and [`schema.json`](schema.json) |
| File names | [`scripts/build.sh`](scripts/build.sh) and [`release.yml`](.github/workflows/release.yml) |

The checks compare these files with each other, so update them together. Contact details and headings the checks look for are at the top of [`scripts/check.py`](scripts/check.py) and [`scripts/ats/grade.py`](scripts/ats/grade.py).

## Checks

| Command | What it checks |
| --- | --- |
| `python3 scripts/check.py` | Skills, projects, dates, and highlights match across every source file |
| `python3 scripts/check.py --pdf Anish_Shobith_P_S_Resume.pdf` | One page, both attachments present, contact line intact |
| `scripts/ats/run.sh Anish_Shobith_P_S_Resume.pdf` | Every parser scores at least its saved [baseline](scripts/ats/baseline.json) |

Build the parsers once before the last one. They run offline, and a full pass takes about ten seconds.

```sh
(cd scripts/ats && docker buildx bake)
```

After a change you meant to make, save the new scores by adding `--update`.

<details>
<summary>The parsers</summary>

- **Résumé parsers:** [OpenResume](https://github.com/xitanggg/open-resume), [ATS Screener](https://github.com/sunnypatell/ats-screener), [resume-parser](https://github.com/perminder-klair/resume-parser), [ResumeParser](https://github.com/antonydeepak/ResumeParser) (GATE), and [pyresparser](https://github.com/OmkarPathak/pyresparser)
- **Text engines:** Apache Tika, [OpenCATS](https://github.com/opencats/OpenCATS)' PDF command, Poppler, pdf.js, PDFium, PyMuPDF, pypdf, pdfminer.six, pdfplumber, MarkItDown, and Tesseract OCR

ATS Screener also scores the résumé against six commercial systems. Those are its own rules, not vendor scores, and are kept only to spot changes.

</details>

## How it works

### Metadata

`\hypersetup` in `main.tex` writes the XMP. Two things to know before changing it: it has to stay in `main.tex`, because `hyperxmp` writes nothing when it runs from a `.sty` file, and LaTeX commands inside its values silently break the output.

```sh
exiftool -xmp:all Anish_Shobith_P_S_Resume.pdf
```

### Embedded data

`embedfile` attaches both JSON files through the PDF's standard name tree, where tools can find them. To read them back with [pypdf](https://pypi.org/project/pypdf/):

```python
import pypdf

reader = pypdf.PdfReader("Anish_Shobith_P_S_Resume.pdf")
for name, data in reader.attachments.items():
    print(f"--- {name} ---")
    print(data[0].decode("utf-8"))
```

### Links parsers can read

The header shows `n10nce.dev/github`, but parsers get `github.com/anishshobithps`. The `\atslink` macro sets each letter in one of several identical-looking XCharter variants, and gives it a share of the real address through the font's `/ToUnicode` map. The text stays visible and in place, so it also works in parsers that ignore `/ActualText`. OCR still reads the short link.

`\atstext` does the same for plain text: the page says "GDSC", and parsers read the full name.

### Releases

Every pull request and push to `main` that touches the résumé builds both PDFs and runs all the checks. If they pass, a push to `main` publishes the next version.

> [!NOTE]
> The PDF is not tagged, so it doesn't claim PDF/UA accessibility.

## License

[Apache-2.0](LICENSE)
