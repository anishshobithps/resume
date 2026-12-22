import { readFile } from "node:fs/promises";
import { getDocument } from "pdfjs-dist/legacy/build/pdf.mjs";

const pageText = async (pdf, pageNumber) => {
  const page = await pdf.getPage(pageNumber);
  const { items } = await page.getTextContent();
  return items.map((item) => item.str + (item.hasEOL ? "\n" : "")).join("");
};

export const parse = async (path) => {
  const data = new Uint8Array(await readFile(path));
  const pdf = await getDocument({ data, verbosity: 0 }).promise;
  const pages = [];
  for (let page = 1; page <= pdf.numPages; page++) {
    pages.push(await pageText(pdf, page));
  }
  return { kind: "text", text: pages.join("\n") };
};
