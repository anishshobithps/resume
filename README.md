![resume](https://socialify.git.ci/anishshobithps/resume/image?description=1&font=Inter&forks=1&issues=1&language=1&name=1&owner=1&pattern=Solid&pulls=1&stargazers=1&theme=Auto)

My résumé, written in LaTeX and compiled in a reproducible Docker image — a
clean single-page PDF that doubles as a small software project: versioned, built
in CI, and layered with metadata that parsers, crawlers, and screen readers can
read.

## Why

It started with a PDF viewer showing "resume" instead of my name in its title
bar. That small annoyance turned into a question — what _is_ a PDF, what metadata
can it carry, and how much of a résumé can a machine actually understand? The
answer became this repo: a résumé treated like a production system rather than a
Word file.

📝 Full write-up — **[Making my resume machine-readable](https://anishshobithps.com/blog/making-my-resume-machine-readable)**.

## Prerequisites

- [Docker](https://docs.docker.com/) — builds the LaTeX toolchain
- [Git](https://git-scm.com/)

Optional, for verifying the output:

- [`exiftool`](https://exiftool.org/) — inspect embedded XMP metadata
- [`pdftotext`](https://poppler.freedesktop.org/) (poppler) — confirm ATS text extraction
- `python3` + [`pypdf`](https://pypi.org/project/pypdf/) — read embedded attachments

> [!NOTE]
> Compilation runs inside a custom Docker image with a pinned base image,
> TinyTeX release, and dated TeX Live snapshot, so the same sources typeset the
> same way everywhere. To upgrade, change the versions at the top of the
> [`Dockerfile`](.docker/Dockerfile). The image is amd64-only (pinned in the
> Dockerfile), so pass `--platform=linux/amd64` on Apple Silicon and other
> arm64 hosts. `--provenance=false` stops Buildx from wrapping the result in a
> manifest list (with attestations) that won't load into the local image store —
> without it, `docker build` reports success but `docker run` can't find the
> image and tries to pull it from a registry.

## How to Use

**1. Clone the repository**

```sh
git clone https://github.com/anishshobithps/resume.git
cd resume
```

**2. Build the Docker image**

```sh
docker build --platform=linux/amd64 --provenance=false -t latex-builder .docker
```

**3. Compile the resume**

```sh
docker run --rm --platform=linux/amd64 -v "$(pwd):/data" \
  latex-builder -jobname="Anish_Shobith_P_S_Resume" main.tex
```

> [!NOTE]
> `-jobname` controls the output filename — change it as you wish. Run the
> command twice if you add cross-references or metadata that need a second
> pass to settle (the CI compiles twice for this reason).

Or build both release PDFs at once, the main one and the copy for job portals:

```sh
scripts/build.sh
```

**4. Check it**

```sh
python3 scripts/check.py
python3 scripts/check.py --pdf Anish_Shobith_P_S_Resume.pdf
```

The first command checks that skills, projects, highlights, and dates match
across `sections/`, `resume.json`, `schema.json`, and the PDF keywords. The
second needs poppler and checks that the PDF is one page, carries both
attachments, and extracts the canonical links.

**5. Check how ATS parsers read it**

```sh
(cd scripts/ats && docker buildx bake)
scripts/ats/run.sh Anish_Shobith_P_S_Resume.pdf
```

This runs the PDF through open source resume parsers and text engines in Docker,
without network access, and grades what each one recovers against `resume.json`.
It fails if any score drops below [`baseline.json`](./scripts/ats/baseline.json).
After an intended change, save new scores with `--update`:

```sh
scripts/ats/run.sh Anish_Shobith_P_S_Resume.pdf --update
```

The `ats-screener/<platform>` rows are that project's rule-based imitation of
commercial systems, not vendor scores. They are kept only to spot changes.

## ATS & text extraction

The PDF is engineered so automated systems read it as cleanly as a person does.

### Vanity links that ATS still understand

The header displays short vanity URLs (`n10nce.dev/github`, `n10nce.dev/linkedin`),
but text extractors read the **canonical** `github.com/…` and `linkedin.com/in/…`
strings, so profile detection works while the page stays branded. The `\atslink`
macro sets each visible character in one of several identical-looking XCharter
variants and gives that character its own share of the canonical address through
the font's `/ToUnicode` map. It is ordinary visible text, so parsers that ignore
`/ActualText` still read it, in the right place on the line: Poppler, pdf.js,
pypdf, pdfminer, pdfplumber, PDFium, and MuPDF all agree. OCR-based tools still
read the printed short URL. The link's `href` points at the `n10nce.dev` redirect,
keeping any click analytics intact. `\atstext` does the same for plain text, so
the printed "GDSC" extracts as its full name.

Verify it:

```sh
pdftotext Anish_Shobith_P_S_Resume.pdf - | grep -iE 'github|linkedin'
# prints the canonical github.com / linkedin.com URLs, not n10nce.dev
```

### Clean text extraction

`formatting.sty` enables Unicode glyph mapping (`glyphtounicode`,
`\pdfgentounicode`), so copied and extracted text comes out as real characters
rather than a jumble of ligatures. The PDF is not tagged (`pdfinfo` reports
`Tagged: no`), so it does not claim PDF/UA conformance.

### Embedded structured data

The compiled PDF carries rich metadata across several standards, readable by ATS
platforms, semantic crawlers, and document parsers:

| Standard           | Source                     | Description                                                      |
| ------------------ | -------------------------- | ---------------------------------------------------------------- |
| XMP / Dublin Core  | `\hypersetup` in `main.tex`| Title, author, keywords, rights, language, dates                 |
| IPTC Core          | `\hypersetup` in `main.tex`| Contact email, URL, address                                      |
| Schema.org JSON-LD | `schema.json` (embedded)   | Person, occupation, education, awards, projects, and skills      |
| JSON Resume        | `resume.json` (embedded)   | Open, machine-readable resume format                             |

> [!NOTE]
> Two traps the write-up documents (and this repo works around):
> `\hypersetup` must stay in [`main.tex`](./main.tex) — `hyperxmp` emits no XMP
> if it runs from a `.sty` file. And avoid LaTeX commands inside metadata values
> (`\DTMtoday`, `\textendash`, …); they silently corrupt the XMP block instead
> of erroring. Attachments use `embedfile` (spec-compliant name tree), not
> `attachfile2`, whose annotations parsers can't see.

> [!TIP]
> Apache Tika, which many hiring systems build on, appends attached files to the
> page text by default, so an ATS can see the raw JSON next to the resume. Each
> release therefore ships two PDFs with the same page: the main one keeps the
> attachments, and the `_ATS` copy leaves them out for job portals.

Inspect the XMP metadata:

```sh
exiftool -xmp:all Anish_Shobith_P_S_Resume.pdf
```

Extract the embedded JSON attachments:

```sh
python3 -c "
import pypdf
r = pypdf.PdfReader('Anish_Shobith_P_S_Resume.pdf')
for name, data in r.attachments.items():
    print(f'--- {name} ---')
    print(data[0].decode('utf-8'))
"
```

## Customization

- **Content** — edit the files in [`sections/`](./sections/); adjust PDF metadata in [`main.tex`](./main.tex).
- **Formatting** — change layout, fonts, and macros in [`formatting.sty`](./formatting.sty).
- **Links** — point [`sections/header.tex`](./sections/header.tex) at your own handles; `\atslink{href}{visible}{extracted}` sets the displayed text and the canonical string ATS should read.
- **Structured data** — update [`schema.json`](./schema.json) and [`resume.json`](./resume.json) to reflect your own information.

## Releases

> [!IMPORTANT]
> GitHub Actions builds and checks the PDF on every pull request and push to
> `main` that touches the sources, then compares every ATS parser with the saved
> baseline. Pushes to `main` (and manual runs on it) publish both PDFs as a new
> release, but only if every check passes.

Download the latest compiled PDF from the [Releases](https://github.com/anishshobithps/resume/releases/latest) page.

## License

Licensed under the Apache-2.0 License. See [`LICENSE`](./LICENSE) for details.
