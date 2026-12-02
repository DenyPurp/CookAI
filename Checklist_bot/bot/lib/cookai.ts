/** CookAI repo this agent is allowed to read. */
export const COOKAI_OWNER = "DenyPurp";
export const COOKAI_REPO = "CookAI";
export const COOKAI_FULL_NAME = `${COOKAI_OWNER}/${COOKAI_REPO}`;

/** Project Library folder for checklist reports. */
export const STORE_ROOT =
  "/cursor/stores/bc-7d5c9dac-959a-4ca0-9afb-b4f80b0c8de2";
export const STORE_REPORTS_DIR = `${STORE_ROOT}/docs/checklist-reports`;

export const REPORT_MAX_CHARS = 100_000;

export function isCookAIRepo(fullName: string): boolean {
  return fullName.trim().toLowerCase() === COOKAI_FULL_NAME.toLowerCase();
}
