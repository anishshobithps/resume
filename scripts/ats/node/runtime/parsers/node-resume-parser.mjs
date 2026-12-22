import { mkdtemp, readFile, rm } from "node:fs/promises";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fieldsResult, lines } from "../fields.mjs";

const { parseResumeFile } = createRequire(import.meta.url)("../node-resume-parser/src/index.js");

const readParts = async (path) => {
  const directory = await mkdtemp(join(tmpdir(), "resume-"));
  try {
    const name = await parseResumeFile(path, directory);
    return JSON.parse(await readFile(join(directory, `${name}.json`), "utf8"));
  } finally {
    await rm(directory, { recursive: true });
  }
};

export const parse = async (path) => {
  const parts = await readParts(path);
  return fieldsResult({
    name: parts.name ?? "",
    email: parts.email ?? "",
    links: lines(parts.profiles),
    projects: lines(parts.projects),
    skills: lines(parts.skills),
  });
};
