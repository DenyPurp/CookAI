import * as z from "zod/v4";

const ZERO_SHA = "0000000000000000000000000000000000000000";

const pushPayloadSchema = z.object({
  ref: z.string().optional(),
  after: z.string().optional(),
  deleted: z.boolean().optional(),
  commits: z
    .array(
      z.object({
        id: z.string(),
        message: z.string().optional(),
        added: z.array(z.string()).optional(),
        removed: z.array(z.string()).optional(),
        modified: z.array(z.string()).optional(),
      }),
    )
    .optional(),
});

export type PushPrompt = {
  title: string;
  message: string;
};

/**
 * Build the model prompt for a GitHub `push` delivery.
 * Returns null for branch deletes and payloads without a new SHA.
 */
export function pushPrompt(payload: unknown, fullName: string): PushPrompt | null {
  const parsed = pushPayloadSchema.safeParse(payload);
  if (!parsed.success) {
    return null;
  }
  const push = parsed.data;
  if (push.deleted === true) {
    return null;
  }
  const sha = push.after?.trim() ?? "";
  if (sha === "" || sha === ZERO_SHA) {
    return null;
  }

  const commits = push.commits ?? [];
  const files = new Set<string>();
  const commitLines: string[] = [];
  for (const commit of commits.slice(0, 20)) {
    const subject = (commit.message ?? "").split("\n")[0] ?? "";
    commitLines.push(`- ${commit.id.slice(0, 7)} ${subject}`.trimEnd());
    for (const filePath of [
      ...(commit.added ?? []),
      ...(commit.modified ?? []),
      ...(commit.removed ?? []),
    ]) {
      files.add(filePath);
    }
  }
  const fileLines = [...files].slice(0, 80).map((filePath) => `- ${filePath}`);

  const message = [
    `Push в ${fullName}.`,
    `Ветка: ${push.ref ?? "(ветка не указана)"}`,
    `SHA: ${sha}`,
    "",
    "Составь короткий отчёт на русском по чеклисту CookAI и сохрани его одним вызовом save_checklist_report.",
    "Не публикуй комментарии, ревью, реакции, лейблы и статусы в GitHub.",
    "Сначала открой skill checklist-remaining. Затем вызови read_cookai_change с этим SHA. Затем save_checklist_report и передай этот SHA в commitSha.",
    "",
    commitLines.length === 0
      ? "Список коммитов в событии пуст. Смотри дерево по SHA через read_cookai_change."
      : "Коммиты в push:",
    ...commitLines,
    "",
    fileLines.length === 0
      ? "Список файлов в событии пуст."
      : "Файлы из события (это не полный diff):",
    ...fileLines,
  ].join("\n");

  return {
    title: `Чеклист ${sha.slice(0, 7)}`,
    message,
  };
}
