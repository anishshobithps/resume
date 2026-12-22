import json
import sys
import traceback
from contextlib import redirect_stdout

SUPPORTED = ["name", "email", "titles", "companies", "degrees", "skills"]


def parse(path):
    from pyresparser import ResumeParser

    return ResumeParser(path).get_extracted_data()


def map_fields(data):
    return {
        "name": data["name"] or "",
        "email": data["email"] or "",
        "links": [],
        "schools": data["college_name"] or [],
        "degrees": data["degree"] or [],
        "titles": data["designation"] or [],
        "companies": data["company_names"] or [],
        "dates": [],
        "projects": [],
        "skills": data["skills"] or [],
    }


def evaluate(path):
    try:
        data = parse(path)
        print("RAW " + json.dumps(data, ensure_ascii=False), file=sys.stderr)
        return {"kind": "fields", "fields": map_fields(data), "supported": SUPPORTED}
    except Exception as problem:
        traceback.print_exc()
        return {"kind": "error", "error": repr(problem)}


def main():
    with redirect_stdout(sys.stderr):
        result = evaluate(sys.argv[1])
    print(json.dumps({"pyresparser": result}, ensure_ascii=False))


if __name__ == "__main__":
    main()
