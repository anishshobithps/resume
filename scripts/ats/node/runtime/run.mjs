import { fork } from "node:child_process";
import { fileURLToPath } from "node:url";

const PARSERS = ["openresume", "ats-screener", "node-resume-parser", "pdfjs"];
const TIMEOUT_MS = 15000;
const WORKER = fileURLToPath(new URL("./worker.mjs", import.meta.url));

const failure = (error) => ({ kind: "error", error });

const runParser = (name, pdf) =>
  new Promise((resolve) => {
    const child = fork(WORKER, [name, pdf], {
      stdio: ["ignore", "ignore", "ignore", "ipc"],
      timeout: TIMEOUT_MS,
      killSignal: "SIGKILL",
    });
    child.once("message", (result) => {
      resolve(result);
      child.kill();
    });
    child.once("exit", (code, signal) => resolve(failure(`exited without a result (${signal ?? code})`)));
  });

const pdf = process.argv[2] ?? "/in/resume.pdf";
const results = await Promise.all(PARSERS.map((name) => runParser(name, pdf)));
const report = Object.fromEntries(PARSERS.map((name, index) => [name, results[index]]));
process.stdout.write(`${JSON.stringify(report)}\n`);
