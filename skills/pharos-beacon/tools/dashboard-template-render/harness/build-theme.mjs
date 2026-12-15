// Mirrors mantine-themes/scripts/build.ts, with esbuild instead of tsc.
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { dirname, join, relative, sep } from "node:path";
import { transform } from "lightningcss";
import { transformSync } from "esbuild";

const ROOT = process.argv[2], OUT = process.argv[3];
const SRC = join(ROOT, "src"), DIST = join(OUT, "dist");
const TARGETS = { chrome: 95 << 16, edge: 95 << 16, firefox: 95 << 16, safari: 15 << 16 };
const walk = (d, m) => readdirSync(d, { withFileTypes: true }).flatMap((e) => {
  const p = join(d, e.name);
  return e.isDirectory() ? walk(p, m) : m(p) ? [p] : [];
}).sort();

for (const f of walk(SRC, (p) => /\.tsx?$/.test(p) && !p.endsWith(".d.ts"))) {
  const rel = relative(SRC, f).split(sep).join("/");
  let code = transformSync(readFileSync(f, "utf8"), {
    loader: f.endsWith("x") ? "tsx" : "ts", jsx: "automatic", format: "esm", target: "es2020",
  }).code;
  code = code.replace(/(from\s+["'])(\.[^"']*\.module\.css)(["'])/g, "$1$2.js$3");
  code = code.replace(/((?:from|import)\s*["'])(\.\.?\/[^"']*)(["'])/g, (m, a, p, c) => {
    if (/\.(js|css)$/.test(p)) return m;
    const base = join(dirname(f), p);
    if (existsSync(base + ".ts") || existsSync(base + ".tsx")) return a + p + ".js" + c;
    if (existsSync(join(base, "index.ts")) || existsSync(join(base, "index.tsx"))) return a + p + "/index.js" + c;
    return m;
  });
  const out = join(DIST, rel.replace(/\.tsx?$/, ".js"));
  mkdirSync(dirname(out), { recursive: true });
  writeFileSync(out, code);
}

const compiled = [];
for (const file of walk(SRC, (p) => p.endsWith(".module.css"))) {
  const rel = relative(SRC, file).split(sep).join("/");
  const r = transform({
    filename: `src/${rel}`, code: readFileSync(file),
    cssModules: { pattern: "pharos-[hash]-[local]" }, minify: false, targets: TARGETS,
  });
  compiled.push(`/* ${rel} */\n${r.code.toString().trim()}\n`);
  const map = {};
  for (const [n, e] of Object.entries(r.exports ?? {})) map[n] = [e.name, ...e.composes.map((c) => c.name)].join(" ");
  const out = join(DIST, `${rel}.js`);
  mkdirSync(dirname(out), { recursive: true });
  writeFileSync(out, `export default ${JSON.stringify(map, null, 2)};\n`);
}
mkdirSync(join(DIST, "styles"), { recursive: true });
writeFileSync(join(DIST, "styles", "components.css"), compiled.join("\n"));
writeFileSync(join(OUT, "package.json"), readFileSync(join(ROOT, "package.json")));
