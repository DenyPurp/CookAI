import { defineTool } from "@grok/agent-sdk/tools";
import * as z from "zod/v4";

import { COOKAI_FULL_NAME, COOKAI_OWNER, COOKAI_REPO } from "../lib/cookai.js";

const PATCH_CHARS = 2_000;
const MAX_FILES = 30;

const inputSchema = z.object({
  ref: z
    .string()
    .min(1)
    .max(200)
    .describe("Commit SHA or branch on DenyPurp/CookAI."),
  pullNumber: z
    .number()
    .int()
    .positive()
    .optional()
    .describe("When set, list this pull request's files instead of one commit."),
});

type FileView = {
  filename: string;
  status?: string;
  additions?: number;
  deletions?: number;
  patch?: string;
  patchTruncated?: boolean;
};

function validRef(ref: string): boolean {
  if (ref.includes("..") || ref.startsWith("/") || ref.endsWith("/")) {
    return false;
  }
  return /^[A-Za-z0-9._/-]+$/.test(ref);
}

function clipPatch(patch: string | undefined): Pick<FileView, "patch" | "patchTruncated"> {
  if (patch === undefined || patch === "") {
    return {};
  }
  if (patch.length <= PATCH_CHARS) {
    return { patch };
  }
  return { patch: patch.slice(0, PATCH_CHARS), patchTruncated: true };
}

function errorMessage(error: unknown): string {
  if (error instanceof Error) {
    return error.message.slice(0, 500);
  }
  return "GitHub request failed";
}

export default defineTool({
  description:
    "Read one commit or pull request on DenyPurp/CookAI (message, file list, truncated patches). Read-only. Does not post to GitHub.",
  effect: "read",
  inputSchema,
  async execute({ ref, pullNumber }, ctx) {
    const trimmed = ref.trim();
    if (!validRef(trimmed)) {
      return {
        ok: false as const,
        repository: COOKAI_FULL_NAME,
        error: "ref must be a commit SHA or branch name on DenyPurp/CookAI.",
      };
    }

    try {
      const octokit = await ctx.host.github.getOctokit();
      if (pullNumber !== undefined) {
        const listed = await octokit.rest.pulls.listFiles({
          owner: COOKAI_OWNER,
          repo: COOKAI_REPO,
          pull_number: pullNumber,
          per_page: MAX_FILES,
          page: 1,
        });
        const files: FileView[] = listed.data.slice(0, MAX_FILES).map((file) => ({
          filename: file.filename,
          status: file.status,
          additions: file.additions,
          deletions: file.deletions,
          ...clipPatch(file.patch),
        }));
        return {
          ok: true as const,
          repository: COOKAI_FULL_NAME,
          ref: trimmed,
          pullNumber,
          files,
          truncated: listed.data.length >= MAX_FILES,
        };
      }

      const commit = await octokit.rest.repos.getCommit({
        owner: COOKAI_OWNER,
        repo: COOKAI_REPO,
        ref: trimmed,
      });
      const sourceFiles = commit.data.files ?? [];
      const files: FileView[] = sourceFiles.slice(0, MAX_FILES).map((file) => ({
        filename: file.filename,
        status: file.status,
        additions: file.additions,
        deletions: file.deletions,
        ...clipPatch(file.patch),
      }));
      return {
        ok: true as const,
        repository: COOKAI_FULL_NAME,
        ref: commit.data.sha,
        message: commit.data.commit.message.slice(0, 2_000),
        files,
        truncated: sourceFiles.length > MAX_FILES,
      };
    } catch (error) {
      return {
        ok: false as const,
        repository: COOKAI_FULL_NAME,
        ref: trimmed,
        error: errorMessage(error),
      };
    }
  },
});
