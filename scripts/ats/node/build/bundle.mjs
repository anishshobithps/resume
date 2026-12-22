import { build } from "esbuild";

const shared = {
  bundle: true,
  format: "esm",
  platform: "node",
  target: "node22",
  outExtension: { ".js": ".mjs" },
  logLevel: "error",
};

await build({
  ...shared,
  entryPoints: { openresume: "/src/openresume/src/app/lib/parse-resume-from-pdf/index.ts" },
  alias: {
    lib: "/src/openresume/src/app/lib",
    "pdfjs-dist/build/pdf.worker.entry": "/build/worker-path.mjs",
    "pdfjs-dist": "/build/pdfjs.mjs",
  },
  external: ["pdfjs-legacy"],
  nodePaths: ["/build/node_modules"],
  tsconfigRaw: {},
  outdir: "/out",
});

await build({
  ...shared,
  entryPoints: {
    "screener-parser": "/src/ats-screener/src/lib/engine/parser/index.ts",
    "screener-scorer": "/src/ats-screener/src/lib/engine/scorer/engine.ts",
  },
  alias: {
    $engine: "/src/ats-screener/src/lib/engine",
    "pdfjs-dist": "pdfjs-dist/legacy/build/pdf.mjs",
  },
  external: ["pdfjs-dist", "mammoth"],
  splitting: true,
  tsconfigRaw: {},
  outdir: "/out",
});
