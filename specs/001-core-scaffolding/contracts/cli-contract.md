# CLI Contracts: Pysnap v1.0

**Phase**: 1 (Design & Contracts)
**Branch**: `001-core-scaffolding`

This document defines the command-line interface contract for pysnap
v1.0. All commands, arguments, and flags documented here are part of
the public API and are subject to the backward compatibility guarantees
in Constitution Principle III.

---

## Command: `pysnap create`

Scaffold a new Python project.

```
pysnap create <project_name> [OPTIONS]
```

### Arguments

| Argument     | Type   | Required | Description                             |
| ------------ | ------ | -------- | --------------------------------------- |
| project_name | string | Yes      | Name of the project directory to create |

### Options

| Flag                   | Type   | Default   | Description                            |
| ---------------------- | ------ | --------- | -------------------------------------- |
| --framework, -f        | choice | fastapi   | Web framework (fastapi, django, flask) |
| --db, -d               | choice | sqlite    | Database (sqlite, postgresql, none)    |
| --auth / --no-auth     | bool   | --no-auth | Include JWT authentication             |
| --docker / --no-docker | bool   | --docker  | Include Dockerfile and docker-compose  |
| --ci / --no-ci         | bool   | --ci      | Include GitHub Actions CI/CD           |
| --pm                   | choice | uv        | Package manager (uv, pip, poetry)      |
| --tests / --no-tests   | bool   | --tests   | Include pytest test suite              |
| --output, -o           | path   | .         | Output directory                       |
| --no-preview           | bool   | False     | Skip the file tree preview             |
| --no-validate          | bool   | False     | Skip post-generation validation        |

### Behavior

- If any option is omitted AND stdin is a TTY, prompt interactively.
- If all options are provided OR stdin is not a TTY, skip all prompts.
- If --no-preview is not set, display a tree preview before generating.
- After generation, run validation unless --no-validate is set.

### Exit Codes

| Code | Meaning                                                           |
| ---- | ----------------------------------------------------------------- |
| 0    | Success                                                           |
| 1    | Error (directory exists, invalid options, generation failed)      |
| 2    | Validation failed (project generated but validation found issues) |
| 130  | Interrupted by Ctrl+C (partial project cleaned up)                |

---

## Command: `pysnap add`

Add boilerplate to an existing project.

```
pysnap add <component>
```

### Arguments

| Argument  | Type   | Required | Description                     |
| --------- | ------ | -------- | ------------------------------- |
| component | choice | Yes      | One of: docker, ci, auth, tests |

### Options

| Flag            | Type   | Default     | Description                                   |
| --------------- | ------ | ----------- | --------------------------------------------- |
| --framework, -f | choice | auto-detect | Framework (auto-detected from pyproject.toml) |
| --db, -d        | choice | auto-detect | Database (auto-detected from pyproject.toml)  |
| --pm            | choice | auto-detect | Package manager (auto-detected)               |
| --force         | bool   | False       | Overwrite existing files without asking       |

### Behavior

- Auto-detects framework and database from `pyproject.toml` if present.
- Warns before overwriting existing files unless --force is set.
- Only adds the requested component; does not modify existing files.

---

## Command: `pysnap update`

Update infrastructure files in a pysnap-generated project.

```
pysnap update [OPTIONS]
```

### Options

| Flag         | Type | Default | Description                             |
| ------------ | ---- | ------- | --------------------------------------- |
| --accept-all | bool | False   | Accept all updates without confirmation |
| --dry-run    | bool | False   | Show diffs without writing changes      |

### Behavior

- Reads `.pysnap.json` from the current directory.
- Errors if `.pysnap.json` does not exist.
- Re-renders infrastructure files from the current template version.
- Shows unified diff for each changed file.
- Prompts for confirmation per file unless --accept-all is set.

---

## Command: `pysnap use`

Scaffold from a community template.

```
pysnap use <template_url> <project_name> [OPTIONS]
```

### Arguments

| Argument     | Type   | Required | Description                             |
| ------------ | ------ | -------- | --------------------------------------- |
| template_url | string | Yes      | Git repository URL                      |
| project_name | string | Yes      | Name of the project directory to create |

### Options

Same options as `pysnap create` (--output, --no-preview, --no-validate).
Framework-specific flags depend on the community template's manifest.

---

## Command Group: `pysnap templates`

### `pysnap templates list`

List all available templates (built-in + plugins).

```
pysnap templates list
```

**Output**: Rich table with columns: Name, Framework, Description, Source
(Built-in / Plugin name).

### `pysnap templates search`

Search the community template registry.

```
pysnap templates search <keyword> [OPTIONS]
```

| Flag        | Type   | Default | Description         |
| ----------- | ------ | ------- | ------------------- |
| --framework | choice | all     | Filter by framework |

**Output**: Rich table with columns: Name, Description, Framework, Stars,
Author.

---

## Global Options

| Flag          | Type | Description                  |
| ------------- | ---- | ---------------------------- |
| --version, -v | bool | Show pysnap version and exit |
| --help        | bool | Show command help            |
