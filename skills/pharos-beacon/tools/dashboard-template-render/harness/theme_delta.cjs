// Aturan components.css tema yang teksnya belum ada di snapshot Exodus (bagian 1).
// Usage: node theme_delta.cjs <skill>/assets/exodus-mantine.css  -> theme-delta.css
const { transform } = require("lightningcss");
const fs = require("fs");
const exo = fs.readFileSync(process.argv[2], "utf8").split("\n\n/* ====== 2. web-dashboard-template")[0].replace(/\s+/g, "");
const css = transform({ filename: "a.css", code: fs.readFileSync("node_modules/@utilities/mantine-themes/dist/styles/components.css"), minify: true }).code.toString();
const rules = css.match(/[^{}]+\{[^{}]*\}/g) || [];
fs.writeFileSync("theme-delta.css", "/* @utilities/mantine-themes: aturan baru */\n" + rules.filter((r) => !exo.includes(r.replace(/\s+/g, ""))).join("\n") + "\n");
