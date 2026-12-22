#!/usr/bin/env python3
"""Check that the resume sources agree and that the compiled PDF is publishable."""

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERAL_KEYWORDS = {
    "Software Engineer", "SDE", "Full Stack", "Frontend", "Backend", "Open Source",
    "Cybersecurity", "Mangaluru", "India", "Open to Work", "n10nce", "anishshobithps",
}
ATTACHMENTS = ("resume.json", "schema.json")
EXPECTED_TEXT = (
    "anish.shobith19@gmail.com | n10nce.dev | github.com/anishshobithps | linkedin.com/in/anishshobithps",
    "Google Developer Student Club Lead, SJEC",
    "Education", "Experience", "Projects", "Leadership & Awards", "Skills",
)


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def split_list(text):
    return [item.strip() for item in text.split(",") if item.strip()]


def plain(text):
    text = re.sub(r"\\(?:href|atstext)\{[^}]*\}\{([^}]*)\}", r"\1", text)
    return text.replace("--", "-").replace("\\%", "%").replace("\\&", "&").replace("\\space ", " ").strip()


def without_version(name):
    return re.sub(r" \d+$", "", name)


def tex_skills():
    rows = re.findall(r"\\skills\{([^}]*)\}\{([^}]*)\}", read("sections/skills.tex"))
    return {name: split_list(items) for name, items in rows}


def tex_projects():
    rows = re.findall(r"\\project\s*\{([^}]*)\}\s*\{([^}]*)\}\s*\{([^}]*)\}", read("sections/projects.tex"))
    return [(name, url, [without_version(item) for item in split_list(tech)]) for name, url, tech in rows]


def tex_highlights(section):
    return [plain(item) for item in re.findall(r"\\item (.*)", read(f"sections/{section}.tex"))]


def tex_roles():
    rows = re.findall(r"\\role\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", plain(read("sections/leadership.tex")))
    return [row for row in rows if not row[0].startswith("Hackathon")]


def tex_graduations():
    dates = re.findall(r"\{(?:Expected )?([A-Z][a-z]{2} \d{4})\}", read("sections/education.tex"))
    return [datetime.strptime(date, "%b %Y").strftime("%Y-%m") for date in dates]


def pdf_keywords():
    match = re.search(r"pdfkeywords=\{(.*?)\}", read("main.tex"), re.DOTALL)
    return set(split_list(match.group(1).replace("\n", " ")))


def schema_list(document, name):
    lists = {part["name"]: part["itemListElement"] for part in document["hasPart"]}
    return [item["name"] for item in lists[name]]


def source_pairs():
    resume = json.loads(read("resume.json"))
    person, document = json.loads(read("schema.json"))["@graph"]
    skills, projects = tex_skills(), tex_projects()
    all_skills = [item for items in skills.values() for item in items]
    technologies = {item for _, _, tech in projects for item in tech}

    yield "resume.json skills", {s["name"]: s["keywords"] for s in resume["skills"]}, skills
    yield "schema.json knowsAbout", person["knowsAbout"], all_skills
    yield "schema.json Technical Skills", schema_list(document, "Technical Skills"), [
        f"{name}: {', '.join(items)}" for name, items in skills.items()
    ]
    yield "resume.json projects", [(p["name"], p["url"], p["keywords"]) for p in resume["projects"]], projects
    yield "schema.json workExample", [
        (p["name"], p["url"], p["programmingLanguage"]) for p in person["workExample"]
    ], projects
    yield "schema.json Projects", schema_list(document, "Projects"), [name for name, _, _ in projects]
    for key, section in (("work", "experience"), ("education", "education")):
        found = [item for entry in resume[key] for item in entry["highlights"]]
        yield f"resume.json {key} highlights", found, tex_highlights(section)
    yield "resume.json volunteer", [
        (v["position"], v["organization"], *v["highlights"]) for v in resume["volunteer"]
    ], tex_roles()
    yield "schema.json Leadership and Awards", schema_list(document, "Leadership and Awards"), [
        f"{title}, {organization}" for title, organization, _ in tex_roles()
    ]
    yield "schema.json award", person["award"], [award["title"] for award in resume["awards"]]
    yield "resume.json graduation dates", [e.get("endDate") for e in resume["education"]], tex_graduations()
    yield "main.tex pdfkeywords", pdf_keywords() - GENERAL_KEYWORDS, set(all_skills) | technologies


def check_sources():
    return [
        f"{label} does not match the other sources\n  found:    {found}\n  expected: {expected}"
        for label, found, expected in source_pairs()
        if found != expected
    ]


def run(*command):
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


def extracted_text(path):
    return " ".join(run("pdftotext", path, "-").split())


def check_ats_copy(path, original):
    problems = []
    if not run("pdfdetach", "-list", path).startswith("0 embedded files"):
        problems.append("the ATS copy must not carry attachments")
    if extracted_text(path) != extracted_text(original):
        problems.append("the ATS copy must read the same as the main PDF")
    return problems


def check_pdf(path):
    pages = re.search(r"^Pages:\s+(\d+)$", run("pdfinfo", path), re.MULTILINE)
    attachments = run("pdfdetach", "-list", path)
    text = extracted_text(path)
    problems = []
    if pages is None or pages.group(1) != "1":
        problems.append(f"expected 1 page, found {pages.group(1) if pages else 'none'}")
    problems += [f"missing attachment: {name}" for name in ATTACHMENTS if name not in attachments]
    problems += [f"missing text: {item}" for item in EXPECTED_TEXT if item not in text]
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", help="check this compiled PDF instead of the sources")
    parser.add_argument("--ats-copy", help="also check this attachment-free copy against --pdf")
    args = parser.parse_args()
    if args.ats_copy and not args.pdf:
        parser.error("--ats-copy needs --pdf")
    problems = check_pdf(args.pdf) if args.pdf else check_sources()
    if args.ats_copy:
        problems += check_ats_copy(args.ats_copy, args.pdf)
    for problem in problems:
        print(f"error: {problem}", file=sys.stderr)
    if problems:
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
