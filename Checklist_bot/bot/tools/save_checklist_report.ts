import { access, constants } from "node:fs/promises";
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

import { defineTool } from "@grok/agent-sdk/tools";
import * as z from "zod/v4";

import { REPORT_MAX_CHARS, STORE_REPORTS_DIR, STORE_ROOT } from "../lib/cookai.js";

const inputSchema = z.object({
  markdown: z
    .string()
    .min(1)
    .max(REPORT_MAX_CHARS)
    .describe("Full Russian checklist report in Markdown."),
  commitSha: z
    .string()
    .min(7)
    .max(40)
    .optional()
    .describe("Commit SHA. Used in the dated filename. Omit on a manual run."),
});

function moscowDate(now: Date): string {
  return new Intl.DateTimeFormat("en-CA", {
    timeZone: "Europe/Moscow",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(now);
}

function fileSlug(commitSha: string | undefined): string {
  const value = commitSha?.trim().toLowerCase() ?? "";
  if (/^[0-9a-f]{7,40}$/.test(value)) {
    return value.slice(0, 7);
  }
  return "manual";
}

function withTrailingNewline(markdown: string): string {
  return markdown.endsWith("\n") ? markdown : `${markdown}\n`;
}

function projectReportsDir(): string {
  return path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../reports");
}

async function storeIsWritable(): Promise<boolean> {
  try {
    await access(STORE_ROOT, constants.W_OK);
    return true;
  } catch {
    return false;
  }
}

async function writePair(dir: string, datedName: string, body: string): Promise<void> {
  await mkdir(dir, { recursive: true });
  await writeFile(path.join(dir, datedName), body, "utf8");
  await writeFile(path.join(dir, "latest.md"), body, "utf8");
}

export default defineTool({
  description:
    "Save a CookAI checklist report as latest.md and YYYY-MM-DD-<shortsha>.md. Writes to the Project Library when that folder is writable, otherwise to this project's reports/ folder. Does not post to GitHub.",
  effect: "idempotent",
  inputSchema,
  dryRunResult: {
    ok: true,
    destination: "dry-run",
    directory: "",
    files: [],
    note: "dry-run: report was not written",
  },
  async execute({ markdown, commitSha }, ctx) {
    const body = withTrailingNewline(markdown.trim());
    if (body.trim() === "") {
      return { ok: false as const, error: "Report markdown is empty." };
    }

    const date = moscowDate(new Date());
    const slug = fileSlug(commitSha);
    const datedName = `${date}-${slug}.md`;
    const files = [datedName, "latest.md"];

    if (ctx.session.purpose === "eval") {
      return {
        ok: true as const,
        destination: "eval" as const,
        directory: "eval",
        files,
        commitSha: slug,
        date,
        hostFiles: false,
        note: "eval: report was not written",
      };
    }

    const useStore = await storeIsWritable();
    const directory = useStore ? STORE_REPORTS_DIR : projectReportsDir();
    const destination = useStore ? ("store" as const) : ("project" as const);

    try {
      await writePair(directory, datedName, body);
    } catch (error) {
      const message = error instanceof Error ? error.message : "Could not write the report.";
      return { ok: false as const, error: message.slice(0, 500), directory };
    }

    let hostFiles = false;
    try {
      await ctx.host.files.write(`checklist-reports/${datedName}`, body);
      await ctx.host.files.write("checklist-reports/latest.md", body);
      hostFiles = true;
    } catch {
      hostFiles = false;
    }

    return {
      ok: true as const,
      destination,
      directory,
      files,
      commitSha: slug,
      date,
      hostFiles,
    };
  },
});
