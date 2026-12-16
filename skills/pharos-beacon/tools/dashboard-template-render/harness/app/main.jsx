import "@mantine/core/styles.layer.css";
import "@mantine/dates/styles.css";
import "@mantine/notifications/styles.css";
import "@mantine/charts/styles.css";
import "@mantine/dropzone/styles.css";
import "@mantine/spotlight/styles.css";
import "@utilities/mantine-themes/styles/components.css";
import { createRoot } from "react-dom/client";
import { AppProvider } from "@/providers/AppProvider";
import { AppLayout } from "@/components/AppLayout";

const T = "../../wdt/src/app/(mainframe)/templates/";
const mods = import.meta.glob("../tpl/*/views.tsx");
const ROUTES = {
  "list": ["list", "TemplateView"], "claims-data-table": ["claims-data-table", "TemplateView"], "freeze-column": ["freeze-column", "TemplateView"],
  "table-components": ["table-components", "default"], "cards": ["cards", "default"],
  "kanban": ["kanban", "TemplateView"], "calendar": ["calendar", "TemplateView"], "activity": ["activity", "TemplateView"],
  "claim-detail": ["claim-detail", "TemplateView"], "request-detail": ["request-detail", "TemplateView"],
  "customer-detail": ["customer-detail", "TemplateView"], "document-viewer": ["document-viewer", "TemplateView"],
  "approval-workflow": ["approval-workflow", "TemplateView"], "add-page": ["add-edit-view", "AddPageView"],
  "edit-page": ["add-edit-view", "EditPageView"], "view-page": ["add-edit-view", "ViewPageView"],
  "wizard": ["wizard", "TemplateView"], "dashboard": ["dashboard", "TemplateView"], "reports": ["reports", "TemplateView"],
  "settings": ["settings", "TemplateView"], "profile": ["profile", "TemplateView"], "team": ["team", "TemplateView"],
  "roles-permissions": ["roles-permissions", "TemplateView"], "help-center": ["help-center", "TemplateView"], "autosave-form": ["autosave-form", "TemplateView"],
};
const qs = new URLSearchParams(location.search);
const c = qs.get("c");
if (c) {
  const { Showcase } = await import("./showcase.jsx");
  window.__PATHNAME__ = "/dashboard";
  createRoot(document.getElementById("root")).render(<AppProvider><AppLayout><Showcase c={c} /></AppLayout></AppProvider>);
  throw new Error("__done__");
}
const t = qs.get("t");
const [dir, exp] = ROUTES[t];
window.__PATHNAME__ = "/templates/" + (dir === "add-edit-view" ? "add-edit-view/" + t : dir);
localStorage.setItem("sidebar-expanded", "false");
const key = Object.keys(mods).find((k) => k.endsWith("/" + dir + "/views.tsx"));
if (!key) throw new Error("no module " + dir + " in " + Object.keys(mods).join(","));
const mod = await mods[key]();
const View = mod[exp];
createRoot(document.getElementById("root")).render(<AppProvider><AppLayout><View /></AppLayout></AppProvider>);
