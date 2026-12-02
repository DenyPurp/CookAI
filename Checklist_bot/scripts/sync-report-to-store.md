# Копия отчёта в Project Library

`save_checklist_report` пишет два файла с одним и тем же Markdown:

- `latest.md`
- `YYYY-MM-DD-<shortsha>.md` (дата по Europe/Moscow, SHA — первые 7 символов, иначе `manual`)

Куда:

1. Если каталог `/cursor/stores/bc-7d5c9dac-959a-4ca0-9afb-b4f80b0c8de2` доступен на запись, файлы попадают в `docs/checklist-reports/` этого store.
2. Если store недоступен (обычный хост Agent SDK и ПК Дениса), те же файлы пишутся в `reports/` этого проекта.
3. Инструмент дополнительно кладёт копию в durable files хоста: `checklist-reports/latest.md` и `checklist-reports/YYYY-MM-DD-<shortsha>.md`. Ответ инструмента содержит `hostFiles: true`, когда эта копия записалась.

Комментарии в GitHub инструмент не создаёт.

## Как перенести `reports/` в Library

На машине, где открыт Project store CookAI:

```bash
SRC="reports"
DEST="/cursor/stores/bc-7d5c9dac-959a-4ca0-9afb-b4f80b0c8de2/docs/checklist-reports"
mkdir -p "$DEST"
cp -f "$SRC"/latest.md "$SRC"/*.md "$DEST"/
```

Либо вызови инструмент там, где store смонтирован. Тогда шаг с `cp` не нужен:

```bash
npx --yes "@grok/agent-sdk@0.7.6" tool call save_checklist_report --dir . --input '{"markdown":"# Чеклист CookAI\n","commitSha":"abc1234abc1234abc1234abc1234abc1234abc12"}'
```

На Cursor hosting каталог `reports/` не переживает замену процесса. Для такого прогона смотри `hostFiles` в ответе инструмента или скопируй `reports/` сразу после локального `serve`.
