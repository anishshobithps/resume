import { readFile } from "node:fs/promises";
import { basename } from "node:path";
import "pdfjs-dist/legacy/build/pdf.worker.mjs";
import { parseResume } from "../dist/screener-parser.mjs";
import { scoreResume } from "../dist/screener-scorer.mjs";
import { fieldsResult, present } from "../fields.mjs";

const readResume = async (path) => {
  const file = new File([await readFile(path)], basename(path), { type: "application/pdf" });
  const { success, resume, errors } = await parseResume(file);
  if (!success) throw new Error(errors.join("; "));
  return resume;
};

const formatDates = ({ start, end, isCurrent }) =>
  present([start, isCurrent ? "Present" : end]).join(" - ");

const formatDegree = ({ degree, field }) => present([degree, field]).join(" ");

const toFields = ({ contact, education, experience, projects, skills }) => ({
  name: contact.name ?? "",
  email: contact.email ?? "",
  links: present([contact.linkedin, contact.github, contact.website]),
  schools: present(education.map(({ institution }) => institution)),
  degrees: present(education.map(formatDegree)),
  titles: present(experience.map(({ title }) => title)),
  companies: present(experience.map(({ company }) => company)),
  dates: present([...education, ...experience].map(({ dates }) => formatDates(dates))),
  projects: present(projects.map(({ name }) => name)),
  skills,
});

const toScoringInput = (resume) => ({
  resumeText: resume.rawText,
  resumeSkills: resume.skills,
  resumeSections: resume.sections.map(({ type }) => type),
  experienceBullets: resume.experience.flatMap(({ bullets }) => bullets),
  educationText: resume.education.map(({ rawText }) => rawText).join("\n"),
  hasMultipleColumns: resume.metadata.hasMultipleColumns,
  hasTables: resume.metadata.hasTables,
  hasImages: resume.metadata.hasImages,
  pageCount: resume.metadata.pageCount,
  wordCount: resume.metadata.wordCount,
});

export const score = async (path) => {
  const resume = await readResume(path);
  return { resume, results: scoreResume(toScoringInput(resume)) };
};

export const parse = async (path) => {
  const { resume, results } = await score(path);
  return {
    ...fieldsResult(toFields(resume)),
    scores: Object.fromEntries(results.map(({ system, overallScore }) => [system, overallScore])),
    suggestions: [...new Set(results.flatMap(({ suggestions }) => suggestions))],
  };
};
