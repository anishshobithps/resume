#!/usr/bin/env python3
"""Grade parser output against resume.json and compare it with the saved baseline."""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = Path(__file__).with_name("baseline.json")
TOLERANCE = {"tesseract": 3, "gate": 5, "pyresparser": 5, "ats-screener": 3}
CONTACT_LINE = "{email} | n10nce.dev | github.com/{user} | linkedin.com/in/{user}"


def normalize(text):
    text = re.sub(r"[‐-―]", "-", re.sub(r"[\\•|]", " ", text).replace("’", "'"))
    return re.sub(r"\s+", " ", text).strip().lower()


def month(value):
    return datetime.strptime(value, "%Y-%m").strftime("%b %Y")


def period(job):
    end = month(job["endDate"]) if "endDate" in job else "Present"
    return f"{month(job['startDate'])} - {end}"


def bare_url(url):
    return url.removeprefix("https://")


def expected_fields(resume):
    basics = resume["basics"]
    return {
        "name": [basics["name"]],
        "email": [basics["email"]],
        "links": [bare_url(basics["profiles"][0]["url"])],
        "schools": [entry["institution"] for entry in resume["education"]],
        "degrees": [entry["studyType"] for entry in resume["education"]],
        "titles": [job["position"] for job in resume["work"]],
        "companies": [job["name"].split(" (")[0] for job in resume["work"]],
        "dates": [period(job) for job in resume["work"]] + [month(e["endDate"]) for e in resume["education"]],
        "projects": [project["name"] for project in resume["projects"]],
        "skills": [skill for group in resume["skills"] for skill in group["keywords"]],
    }


def expected_text(resume):
    fields = expected_fields(resume)
    user = resume["basics"]["profiles"][0]["username"]
    highlights = [
        line for key in ("work", "education", "volunteer") for entry in resume[key] for line in entry["highlights"]
    ]
    return [
        CONTACT_LINE.format(email=resume["basics"]["email"], user=user),
        *(f"{role['position']}, {role['organization']}" for role in resume["volunteer"]),
        *(item for key, items in fields.items() if key != "links" for item in items),
        *(bare_url(project["url"]) for project in resume["projects"]),
        *highlights,
    ]


def section_starts(resume):
    fields = expected_fields(resume)
    return [
        f"Education {fields['degrees'][0]}",
        f"Experience {fields['titles'][0]}",
        f"Projects {fields['projects'][0]}",
        "Leadership & Awards",
        f"Skills {resume['skills'][0]['name']}",
    ]


def sections_in_order(text, resume):
    position = 0
    for start in section_starts(resume):
        position = text.find(normalize(start), position)
        if position < 0:
            return False
    return True


def grade_text(text, resume):
    found = normalize(text)
    checks = {item: normalize(item) in found for item in expected_text(resume)}
    checks["section order"] = sections_in_order(found, resume)
    return checks


def spell_months(item):
    return re.sub(r"\d{4}-\d{2}", lambda match: normalize(month(match.group())), item)


def matches(key, wanted, items):
    wanted = normalize(wanted)
    if key == "dates":
        return any(wanted in spell_months(item) for item in items)
    if key in ("name", "titles"):
        return wanted in items
    if key in ("companies", "projects"):
        return any(item.startswith(wanted) for item in items)
    return any(wanted in item for item in items)


def grade_fields(result, resume):
    checks = {}
    for key, expected in expected_fields(resume).items():
        if key not in result["supported"]:
            continue
        value = result["fields"][key]
        items = [normalize(item) for item in ([value] if isinstance(value, str) else value)]
        checks.update({f"{key}: {wanted}": matches(key, wanted, items) for wanted in expected})
    return checks


def grade(result, resume):
    if result["kind"] == "error":
        return {f"error: {result['error']}": False}
    if result["kind"] == "text":
        return grade_text(result["text"], resume)
    return grade_fields(result, resume)


def percent(checks):
    return round(100 * sum(checks.values()) / len(checks), 1)


def grade_all(results, resume):
    scores, misses = {}, {}
    for engine, result in results.items():
        checks = grade(result, resume)
        scores[engine] = percent(checks)
        misses[engine] = [item for item, passed in checks.items() if not passed]
        scores.update({f"{engine}/{platform}": score for platform, score in result.get("scores", {}).items()})
    return scores, misses


def regressions(scores, baseline):
    return [
        f"{engine}: {scores.get(engine, 'missing')} is below the baseline of {expected}"
        for engine, expected in baseline.items()
        if scores.get(engine, -1) < expected - TOLERANCE.get(engine.split("/")[0], 0)
    ]


def print_report(scores, misses, baseline):
    print(f"{'engine':32}{'score':>7}{'baseline':>10}")
    for engine, score in scores.items():
        print(f"{engine:32}{score:>7}{baseline.get(engine, '-'):>10}")
        for item in misses.get(engine, []):
            print(f"    missed: {item[:110]}")


def load_results(paths):
    return {engine: result for path in paths for engine, result in json.loads(Path(path).read_text()).items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", nargs="+", help="JSON files written by the parser images")
    parser.add_argument("--update", action="store_true", help="save these scores as the new baseline")
    args = parser.parse_args()
    resume = json.loads((ROOT / "resume.json").read_text(encoding="utf-8"))
    baseline = json.loads(BASELINE.read_text()) if BASELINE.exists() else {}
    scores, misses = grade_all(load_results(args.results), resume)
    print_report(scores, misses, baseline)
    if args.update:
        BASELINE.write_text(json.dumps(scores, indent=2) + "\n")
        return 0
    problems = regressions(scores, baseline)
    for problem in problems:
        print(f"error: {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
