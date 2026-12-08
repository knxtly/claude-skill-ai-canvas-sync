---
name: canvas-sync
description: Sync local files into AI Canvas node text (python code, sandbox tabs, prompts) without spending tokens on file content, by running a local script that calls the canvas MCP HTTP endpoint directly. Use when the user wants to push/deploy/reflect local code to an AI Canvas, compare local files with canvas nodes, or set up that sync for a project. Prefer this over passing file contents through canvas MCP tool arguments (param_text_patch, node_update).
---

# canvas-sync

`canvas_sync.py` (this folder, stdlib, Python 3.8+) talks to the canvas MCP server over HTTP, so file contents never
enter your context. Run `py "<skill dir>/canvas_sync.py" <command>` (else `python3`) from the project root (config
folder). Bare `/canvas-sync` → run it with no command: `diff` if configured, else a project search by folder name.

## Rules
- Ask every question in Korean.
- Never pass file contents to canvas MCP tools; never print/log/write the token.
- `diff` before `push` (unless told to push anyway) and before `pull --force` (needs a yes; overwrites local files).
- Files, config paths, node titles: only via `move` / `rename`, never by hand or canvas MCP.
- Use a canvas without asking only if the user gave its URL/id, or one project's name loosely equals the folder name
  (`01.skill-test` = `skill test`) and has one canvas. Else (incl. `주의: 비슷한 이름일 뿐이다`) ask.
- Renames change the shared canvas: say so first; after them (and after `push`) ask to refresh open canvas pages.

## Commands
- `diff [--all]`: only items needing attention: `update` / `missing` / `nofile` / `notext` / `badtab` / `badenc` /
  `name` (customName mismatch) / `unmapped` (sync-kind node not in `map`/`ignore`). `--all` adds `same`.
- `push`: refuses all on `name` / `badtab` / `badenc`; patches differing items, re-verifies.
- `pull [--force]`: writes `nofile`; `--force` also overwrites `update` / `badenc`. Refuses on `name`. Re-verifies.
- `doctor`: connection, config, files → `결과 : OK` / `문제 있음`.
- `nodes [canvas id] [--tree] [--preview]`: setting column `map` / `ignore` / `-` (unmapped text) / `n/a` (no text).
  `--tree`: Page/Tabs nesting + edges. `--preview`: first line per text attribute. Never use `canvas_graph`.
- `projects [search]` / `canvases <project id>`: instead of `project_list` / `canvas_list`; ≤5 hits list canvas ids;
  0 hits → loose-name fallback.
- `init <canvas id> [server]`: pairs nodes with existing files by name (`pair` / `unsure` / `nofile`).
- `init <canvas id> --pull [--keep-names] [--dry-run]`: empty folder. Writes `<name>.py`, `<name>/body.html|style.css|
  script.js|head.html`, `<name>.prompt.md` + config. Unusable titles get a fixed name, also set on the canvas
  (`renamed`) unless `--keep-names`. `--dry-run` prints `plan` / `rename` / `clash` only.
- `move <node> <place> [...]`: files + config, all-or-nothing, never overwrites. Place = folder if sandbox/multi-file
  or ends in `/`, else file path.
- `rename <node> <title>`: canvas + config title. `<node>` = id or config title (case-insensitive, unique).

## Config `canvas_sync.config.json`
```json
{"canvas": "<canvas id>",
 "map": {"<node id>": {"customName": "py_load", "sources": {"pythonScript": "backend/load.py"}},
         "<sandbox id>": {"customName": "", "sources": {"html": "web/body.html", "css": "web/style.css", "js": "web/script.js", "head": "web/head.html"}},
         "<prompt id>": {"customName": "agent_qa", "sources": {"questionPrompt": "prompts/q.md"}}}}
```
`customName` verbatim from `nodes` (`""` if none); paths relative to the config; other attribute names from `nodes`.
`"ignore": [ids]` silences `unmapped`; `"server"` only if the MCP server isn't named `canvas`.

## First-time setup
1. Canvas id: URL `.../canvas/<id>`, the no-command run / `projects` → `canvases`, or ask (Rules).
2. Files exist → `init <id>`; settle `unsure` / `nofile` with the user (`map` or `ignore`). Empty folder →
   `init <id> --pull --dry-run`; if it shows `rename` lines, ask; then `--pull` (`--keep-names` if declined).
   Offer "Organizing files".
3. Git repo → ask whether to commit or `.gitignore` the config (no token).
4. `doctor` → `diff`. Many `update`s = likely wrong pairs. Connection error → `claude mcp list`, set `"server"`.

## Organizing files
1. Use `nodes --tree --preview` only (containers = groups, edges = data flow); don't open files.
2. Propose folder → title → new path → new title, with reasons; offer the new file stem as title. Wait for approval.
3. One `move` with all pairs, then `rename`s, then `diff` (all `same`). Report the tree.

## Everyday
- `update` possibly from others → `diff`, ask, then `push` or `pull --force`. `nofile` → `pull`.
- `name` after a canvas rename → confirm, fix the config. `unmapped` → ask: `map` → `pull` (→ `rename`), or `ignore`.
- Pull note `CRLF->LF` needs nothing; an `eol` line stays `update` until pushed once.
- Prompts reach the model verbatim. Canvas-UI edits store markdown escapes (`\#`, `1\.`, `<br>`), so edit locally and
  push. Escaped canvas side in an `update` → ask: `push`, or `pull --force`, un-escape, `push`.
