import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { createHash } from "node:crypto";
import { basename, resolve } from "node:path";
const WDT = resolve(__dirname, "../wdt/src");
export default defineConfig({
  root: __dirname + "/app",
  plugins: [react()],
  define: { "process.env.NEXT_PUBLIC_APP_NAME": '"Exodus"', "process.env.NEXT_PUBLIC_KEYCLOAK_ISSUER": '""', "process.env.NEXT_PUBLIC_APP_VERSION": '"2.24.13"', "process.env.NEXT_PUBLIC_APP_URL": '""' },
  resolve: {
    alias: [
      { find: "@/lib/auth-client", replacement: resolve(__dirname, "shims/auth-client.js") },
      { find: /^@\//, replacement: WDT + "/" },
      { find: "next/link", replacement: resolve(__dirname, "shims/next-link.jsx") },
      { find: "next/navigation", replacement: resolve(__dirname, "shims/next-navigation.js") },
      { find: "next/image", replacement: resolve(__dirname, "shims/next-image.jsx") },
      { find: /^next$/, replacement: resolve(__dirname, "shims/next.js") },
    ],
    dedupe: ["react", "react-dom", "@mantine/core", "@mantine/hooks"],
  },
  css: {
    modules: {
      generateScopedName(local, filename) {
        const name = basename(filename).replace(/\.module\.css.*$/, "");
        const h = createHash("sha1").update(filename.replace(/.*\/src\//, "src/")).digest("base64").replace(/[^A-Za-z0-9]/g, "").slice(0, 5);
        return `${name}-module__wd${h}__${local}`;
      },
    },
  },
  server: { port: 5173, fs: { allow: [resolve(__dirname, "..")] } },
});
