# Data Model: Pysnap v1.0 Core Scaffolding

**Phase**: 1 (Design & Contracts)
**Branch**: `001-core-scaffolding`

## Entity 1: ProjectOptions

Represents the complete set of configuration choices the developer makes
(or provides via flags) when scaffolding a project.

| Field           | Type | Validation                                                            | Default   |
| --------------- | ---- | --------------------------------------------------------------------- | --------- |
| project_name    | str  | Must be a valid directory name (alphanumeric, hyphens, underscores)   | Required  |
| framework       | str  | One of: "fastapi", "django", "flask", or any plugin-registered name   | "fastapi" |
| database        | str  | One of: "sqlite", "postgresql", "none", or any plugin-registered name | "sqlite"  |
| include_auth    | bool | --                                                                    | False     |
| include_docker  | bool | --                                                                    | True      |
| include_ci      | bool | --                                                                    | True      |
| package_manager | str  | One of: "uv", "pip", "poetry"                                         | "uv"      |
| include_tests   | bool | --                                                                    | True      |

**Derived fields** (computed, not prompted):

- `project_name_slug`: str -- `project_name` with hyphens and spaces replaced by underscores
- `python_version`: str -- Always "3.11" for generated projects

---

## Entity 2: TemplateManifest

Metadata file (`template.json`) inside each template directory that
declares what the template provides and how to render it.

| Field               | Type                      | Validation                                               | Notes                      |
| ------------------- | ------------------------- | -------------------------------------------------------- | -------------------------- |
| name                | str                       | Unique across all templates                              | e.g., "fastapi"            |
| display_name        | str                       | Human-readable                                           | e.g., "FastAPI"            |
| description         | str                       | One-line summary                                         | Shown in `templates list`  |
| version             | str                       | Semantic version                                         | e.g., "1.0.0"              |
| files               | dict[str, dict[str, str]] | Mapping from condition group to {template: output} pairs | See research.md Decision 1 |
| prompts             | list[dict]                | Optional custom prompts for community/plugin templates   | Empty for built-in         |
| hooks.post_generate | list[str]                 | Optional shell commands to run after generation          | Empty for built-in         |

**Condition groups**: `always`, `when_database`, `when_auth`,
`when_docker`, `when_tests`, `when_ci`. The generation engine evaluates
each group against `ProjectOptions` to determine which files to render.

---

## Entity 3: ProjectManifest (.pysnap.json)

Stored in the root of every generated project to support the `update`
command.

| Field                | Type           | Notes                                         |
| -------------------- | -------------- | --------------------------------------------- |
| pysnap_version       | str            | Version of pysnap that generated the project  |
| template             | str            | Template name (e.g., "fastapi")               |
| template_version     | str            | Version of the template at generation time    |
| options              | ProjectOptions | The exact options used to generate            |
| infrastructure_files | list[str]      | Relative paths of files eligible for `update` |
| generated_at         | str            | ISO 8601 timestamp                            |

---

## Entity 4: RegistryEntry

One entry in the community template registry
(`registry/templates.json`).

| Field       | Type      | Notes                                |
| ----------- | --------- | ------------------------------------ |
| name        | str       | Unique template name                 |
| description | str       | One-line summary                     |
| framework   | str       | Primary framework (for filtering)    |
| url         | str       | Git clone URL                        |
| stars       | int       | GitHub star count (manually updated) |
| author      | str       | Template author                      |
| tags        | list[str] | Searchable keywords                  |

---

## Entity 5: PluginRegistration

Returned by a plugin's entry point function to register new options.

| Field         | Type       | Notes                                               |
| ------------- | ---------- | --------------------------------------------------- |
| type          | str        | One of: "framework", "database", "addon"            |
| name          | str        | Unique name (must not conflict with built-in names) |
| display_name  | str        | Human-readable name for prompts                     |
| template_path | str        | Absolute path to the template directory             |
| description   | str        | One-line summary                                    |
| prompts       | list[dict] | Optional additional prompts                         |

---

## Relationships

```mermaid
erDiagram
    ProjectOptions ||--|| TemplateManifest : "selects framework"
    ProjectOptions ||--|| ProjectManifest : "recorded in"
    TemplateManifest ||--|{ TemplateFile : "declares"
    RegistryEntry ||--|| TemplateManifest : "points to"
    PluginRegistration ||--|| TemplateManifest : "provides"
```

## State Transitions

### Project Generation Flow

```
[No Project] --(pysnap create)--> [Prompting]
[Prompting] --(complete)--> [Previewing]
[Previewing] --(confirm)--> [Generating]
[Previewing] --(go back)--> [Prompting]
[Generating] --(success)--> [Validating]
[Generating] --(Ctrl+C)--> [Cleaned Up / No Project]
[Validating] --(pass)--> [Done]
[Validating] --(fail)--> [Done with Warnings]
```

### Update Flow

```
[Existing Project] --(pysnap update)--> [Reading Manifest]
[Reading Manifest] --(no manifest)--> [Error: Not a pysnap project]
[Reading Manifest] --(manifest found)--> [Re-rendering]
[Re-rendering] --(diffs found)--> [Showing Diffs]
[Re-rendering] --(no diffs)--> [Already Up to Date]
[Showing Diffs] --(accept)--> [Writing Updates]
[Showing Diffs] --(skip)--> [Done]
```
