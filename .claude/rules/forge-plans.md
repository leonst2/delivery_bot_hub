---
paths:
  - ".forge/**"
---

# Editing FORGE artifacts

These rules apply only when editing files under `.forge/`. They are stricter than the repo-wide rules because plan files are parsed by
structure.

## Markdown structure is contractual

The validator parses plan files by structure, not by free text. Stick to the template headings in `.forge/templates/`. If you invent new
sections, the validator may silently ignore them.

## Required fields per task

Every task in `plan.md` MUST have:

- `id` — short, unique within the plan (e.g. `T1`, `T3-extract-config`). Used in the `### <id>: <title>` heading.
- `title` — one sentence, imperative mood ("Add retry to payment gateway").
- `status` — one of `pending`, `in_progress`, `done`, `aborted`.
- `category` — one of `implementation`, `test`, `docs`, `refactor`, `chore`.
- `dependsOn` (**Depends on**) — list of task ids (may be `none`). Must reference tasks declared earlier in the plan.
- `files` (**Files**) — list of relative paths in backticks. Files that don't exist yet are allowed if their parent directory exists in
  the repo; a task that creates a new folder adds `- **Creates directory**: true`. Generated files (lock files, Alembic migrations)
  are listed like any other file. `contracts/` is only changed together with a named core version; robot-side work never appears in
  `Files` and becomes a follow-up in `delivery_bot_core`.
- `description` — one or two paragraphs of intent. No code.

## Required fields per batch

- `id` — short identifier (e.g. `B1`, `B2`).
- `taskIds` — list of task ids contained in this batch.
- `strategy` — `sequential` or `parallel`.

## Forbidden in plans

- **Code blocks** longer than three lines. The plan describes work, not solutions. If you need to paste code to explain something, paste it
  in `research.md` instead.
- **Inline edits** ("change line 42 to ..."). That belongs in the implementer's diff, not the plan.
- **TODO markers without owners**. If a task is conditional, make the condition explicit ("if X, do Y; if not, do Z").

## Encouraged in plans

- **One-sentence rationale** per task. "Why this task" matters more than "what this task".
- **Explicit dependency reasoning** when a `dependsOn` link isn't obvious.
- **Test tasks** as first-class entries. A feature task and its test task can be in the same batch only if they edit different files;
  otherwise, sequence them.

## Never

- Overwrite a non-empty session artifact without asking the user.
- Put secrets, credentials, private endpoints or personal notes in session artifacts.
