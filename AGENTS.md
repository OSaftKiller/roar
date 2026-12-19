# AGENTS.md – Instructions for the roa mod

Crusader Kings III **total conversion** targeting version **1.21.2** (see `descriptor.mod`).

## Workspace

- Work **exclusively in this workspace**
  `C:\Users\Stefan\Documents\Paradox Interactive\Crusader Kings III\mod\roa`
- Files outside the workspace, including the base game and logs, are **read-only**.
- Never create or edit files in the game directory, Steam folders or other mods.

## Read-only references

| Resource | Path |
|---|---|
| Vanilla files | `C:\Program Files (x86)\Steam\steamapps\common\Crusader Kings III\game` |
| Supported commands, script documentation and error logs | `C:\Users\Stefan\Desktop\logs 1.21` |

The log folder contains the script documentation for version 1.21.

- `effects.log` lists all valid effects and their scopes.
- `triggers.log` lists all valid triggers and their scopes.
- `modifiers.log` lists all valid modifiers.
- `event_scopes.log` and `event_targets.log` document scopes, event targets and links.
- `on_actions.log` lists all vanilla on-actions.
- `custom_localization.log` lists custom localization keys.

### Scripting rules

- **Use only effects, triggers, modifiers, scopes and on-actions listed in the logs.** Before using an unfamiliar command or one you are unsure about, check its name, supported scopes and target scopes in the relevant log.
- Never invent commands. If a command is absent from the logs, treat it as unavailable. Find an alternative or ask.
- Follow vanilla syntax, file structure and directory layout.
- Use any error logs added to the log folder later, such as `error.log`, for troubleshooting.

## Vanilla files in the mod

- Copy vanilla files into the mod **only when necessary**, for example when an existing object must be overridden and there is no other way to do so.
- Prefer **new files with a distinctive prefix** such as `roa_…` over vanilla overrides.
- When copying a vanilla file, keep its original name and relative path and change only what is necessary.
- For a total conversion, use `replace_path` in `descriptor.mod` only after consulting the user. It hides entire vanilla directories.

## Conventions

- Follow the vanilla directory layout (`common/`, `events/`, `localization/`, `gfx/`, `gui/`, `history/`, etc.).
- Prefix custom keys, event namespaces, variables and flags with `roa_` to avoid conflicts.
- **Encoding**
  - Save `.yml` localization files as **UTF-8 with BOM**. Use the filename suffix `_l_<language>.yml`. For example, `roa_events_l_german.yml` starts with `l_german:`.
  - Save script files (`.txt`, `.gui`, etc.) as UTF-8 with BOM, following vanilla.
- Indent with tabs, following vanilla.
- Always close braces `{ }` and check their balance after editing.
- Add short comments (`#`) where the logic is unclear.
- **Write all comments in mod files in English**, including scripts, settings and GUI files. Mark changes to vanilla content with `# roa`.

## Root causes and verification

- Fix errors at their source. Check required data such as culture, rite, titles and starting ownership where they are assigned. Compare them with the vanilla and mod files that actually load.
- Never hide log errors with blanket existence checks, constants, empty substitute functions, disabled content or suppressed output. Preserve existing vanilla logic.
- Use guards only for states that can legitimately occur. Describe the specific case in an English comment and test the normal path too. If required data is missing, fix the assignment.
- Explain each new override in English at the top of the file. In localization files, place the explanation immediately after the language header. Remove temporary workarounds once the cause is fixed.
- Distinguish static checks from in-game verification. Report unresolved causes and any runtime tests still outstanding.

## Git

- Commit only on request.
