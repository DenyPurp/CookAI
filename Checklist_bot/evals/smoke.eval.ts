import { defineEval } from "@grok/agent-sdk/evals";

export default defineEval({
  tags: ["smoke"],
  description:
    "A pasted inventory diff is saved as a Russian checklist report via save_checklist_report.",
  async test(t) {
    await t.send(
      [
        "Учебный прогон, не живой GitHub. Дифф уже ниже. Не вызывай read_cookai_change.",
        "Открой skill checklist-remaining и сохрани короткий русский отчёт через save_checklist_report.",
        "В отчёте нужна строка с «пункт 2» и оценкой прогресса. commitSha не передавай.",
        "",
        "Diff:",
        "added backend/inventory/models.py — class InventoryItem(user, product, quantity).",
        "No API and no React UI in this diff.",
      ].join("\n"),
    );
    t.succeeded();
    t.loadedSkill("checklist-remaining");
    t.calledTool("save_checklist_report", {
      status: "completed",
      input: {
        markdown: /пункт\s*2/i,
      },
    });
  },
});
