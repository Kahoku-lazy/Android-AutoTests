export type ReportViewKind = "document" | "legacy_html"

export interface ReportRoute {
  name: "report-generator"
  query: { run: string; name: string }
}

export function reportViewKind(name: string, declared?: string): ReportViewKind {
  if (declared === "document" || declared === "legacy_html") return declared
  return String(name || "").endsWith(".report.json") ? "document" : "legacy_html"
}

export function reportRoute(run: string, name: string): ReportRoute {
  return { name: "report-generator", query: { run, name } }
}
