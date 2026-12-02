import { defaultGitHubAuth, githubChannel } from "@grok/agent-sdk/channels/github";

import { COOKAI_FULL_NAME, isCookAIRepo } from "../lib/cookai.js";
import { pushPrompt } from "../lib/push-prompt.js";

const REPORT_RULES = [
  "Составь короткий отчёт на русском по чеклисту CookAI и сохрани его одним вызовом save_checklist_report.",
  "Не публикуй комментарии, ревью, реакции, лейблы и статусы в GitHub.",
  "Сначала открой skill checklist-remaining.",
].join(" ");

/**
 * Watches DenyPurp/CookAI. Reports go to the Project Library via
 * save_checklist_report. deliverReplies and reactions stay off so the
 * channel never writes to GitHub.
 *
 * A push has no pull-request thread. Returning `{ auth }` is dropped as
 * `no_conversation`, so push starts the turn from a host task.
 * Pure push-to-main still needs a host that actually delivers `push`
 * (`serve --cursor-events` or `github forward` with this channel's
 * webhookEvents). Pull request opened and synchronize are the typed path.
 */
export default githubChannel({
  botName: "Checklist_bot",
  // Push is not a pull-request conversation. Pin a fresh session per delivery
  // so validate does not warn, and each report stays independent.
  continuation: "github.none/v2",
  cursorAccount: {
    repos: [COOKAI_FULL_NAME],
    permissions: "read",
  },
  deliverReplies: false,
  progress: { reactions: false },
  webhookEvents: ["push", "pull_request"],
  onComment: () => null,
  onPullRequest: (ctx, pr) => {
    if (!isCookAIRepo(ctx.repository.fullName)) {
      return null;
    }
    if (pr.action !== "opened" && pr.action !== "synchronize") {
      return null;
    }
    const sha = pr.headSha.trim();
    if (sha === "") {
      return null;
    }
    return {
      auth: defaultGitHubAuth(ctx),
      title: `Чеклист ${sha.slice(0, 7)}`,
      context: [
        REPORT_RULES,
        `Репозиторий: ${ctx.repository.fullName}`,
        `Событие: pull_request ${pr.action}`,
        `SHA: ${sha}`,
        `Ветка: ${pr.headRef}`,
        `PR: #${pr.number} ${pr.title}`,
        `Вызови read_cookai_change с ref ${sha} и pullNumber ${pr.number}. В save_checklist_report передай commitSha ${sha}.`,
      ],
    };
  },
  onEvent: (ctx, event) => {
    if (event.eventName !== "push") {
      return null;
    }
    if (!isCookAIRepo(ctx.repository.fullName)) {
      return null;
    }
    const prompt = pushPrompt(event.payload, ctx.repository.fullName);
    if (prompt === null) {
      return null;
    }
    return {
      task: async ({ send }) => {
        await send(prompt.message, {
          auth: defaultGitHubAuth(ctx),
          title: prompt.title,
        });
      },
    };
  },
});
