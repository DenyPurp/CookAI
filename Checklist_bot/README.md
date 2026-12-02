# Checklist_bot

Агент Agent SDK для диплома CookAI. На push и на pull request (`opened`, `synchronize`) в `DenyPurp/CookAI` он читает встроенный чеклист, смотрит коммит и пишет короткий отчёт на русском.

Отчёт не публикуется в GitHub. Файл `latest.md` и `YYYY-MM-DD-<shortsha>.md` попадают в Project Library:

`/cursor/stores/bc-7d5c9dac-959a-4ca0-9afb-b4f80b0c8de2/docs/checklist-reports/`

Если этот путь на хосте недоступен, те же файлы пишутся в `reports/`. Как скопировать их в Library: `scripts/sync-report-to-store.md`.

## Куда клонировать на ПК Дениса

Каталог проекта: `W:\4 kurs\cookai\Checklist_bot`.

```powershell
cd "W:\4 kurs\cookai"
git clone https://github.com/DenyPurp/Checklist_bot.git Checklist_bot
cd Checklist_bot
npm install
```

Репозиторий `DenyPurp/Checklist_bot` с этой машины не создан: токен агента видит только `DenyPurp/CookAI` и не может создавать репозитории. Создай его под аккаунтом DenyPurp и запушь эту папку. Шаги: `/cursor/stores/bc-7d5c9dac-959a-4ca0-9afb-b4f80b0c8de2/docs/checklist-bot.md`.

## События

Канал: `bot/channels/github.ts`.

- `cursorAccount: { repos: ["DenyPurp/CookAI"], permissions: "read" }`
- `deliverReplies: false` и без реакций: ответов в GitHub нет
- pull request `opened` и `synchronize` запускают ход модели
- `push` обрабатывается в `onEvent`. У push нет PR-треда, поэтому `{ auth }` SDK отбрасывает (`no_conversation`). Ход стартует из `{ task }`
- `webhookEvents`: `push` и `pull_request`

Прямой push в `main` доходит только если хост подписан на событие `push`:

```bash
npx --yes "@grok/agent-sdk@0.7.6" serve --dir . --cursor-events --repo DenyPurp/CookAI
```

или `github forward` (список событий канал уже объявляет). Если поток Cursor отдаёт только pull request, отчёт всё равно пишется на `opened` и `synchronize`. Для push в `main` без PR нужна Automation Cursor или `serve --cursor-events`, который доставляет `push`.

Локальная проверка фикстур (нужен `serve --dev`, подпись не нужна с loopback):

```bash
curl -s -X POST http://127.0.0.1:3000/Checklist_bot/v1/channels/github \
  -H 'content-type: application/json' \
  -H 'x-github-event: push' \
  -d @fixtures/github/push.json
```

Пакет SDK: `@grok/agent-sdk@0.7.6` (версия skills, не 0.7.3).

## Проверки

```bash
npx --yes "@grok/agent-sdk@0.7.6" validate --dir .
npx --yes "@grok/agent-sdk@0.7.6" info --dir . --json
npx tsc --noEmit -p .
```

Модель по умолчанию: `grok-4.7`, `reasoning_effort=high`, `fast=true`.
