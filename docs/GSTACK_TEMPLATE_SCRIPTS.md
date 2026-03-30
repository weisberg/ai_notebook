# How gstack Builds SKILL.md Files: The Template System Explained

A detailed walkthrough of how gstack uses templates and TypeScript scripts to generate
skill documentation for AI agents. Written for someone with strong Python experience
and no Node.js/TypeScript background.

---

## The Big Picture

gstack has ~30 skills (like `/ship`, `/review`, `/investigate`). Each skill needs a
`SKILL.md` file that tells Claude Code what to do when the user invokes that skill.

These SKILL.md files are **generated, not hand-written**. Here's why:

1. **Shared components.** 15+ skills need the same "detect the git base branch" logic.
   Instead of copy-pasting 50 lines into each file, you write it once and inject it.

2. **Multi-host output.** The same skill template produces different output for Claude
   Code vs OpenAI Codex (different path conventions, frontmatter formats, etc.).

3. **Derived from source code.** The browse CLI's command reference table is generated
   directly from the command registry in TypeScript source code. Add a command to
   `commands.ts` and the docs update automatically.

4. **Freshness enforcement.** CI can run `--dry-run` mode to verify that committed
   SKILL.md files match what the templates would produce. Stale docs fail the build.

---

## Python Mental Model

If you're coming from Python, think of it like this:

```
gstack's system                     Python equivalent
─────────────────                   ─────────────────
SKILL.md.tmpl files                 Jinja2 templates (.j2 files)
{{PLACEHOLDER}} tokens              {{ variable }} in Jinja2
scripts/resolvers/*.ts              Template context functions (what you'd pass to render())
scripts/gen-skill-docs.ts           The render script (reads templates, calls resolvers, writes output)
bun run gen:skill-docs              python render_templates.py
SKILL.md files (generated)          The rendered .html/.md output
```

The key difference: gstack doesn't use a template engine library. It uses a simple
regex-based find-and-replace (`{{WORD}}` → call a function, insert the result). No
loops, no conditionals in the template language itself. All logic lives in TypeScript
resolver functions.

---

## The Files and What They Do

### Template files: `*/SKILL.md.tmpl`

These are the **source of truth** for each skill's documentation. They live next to
each skill (e.g., `ship/SKILL.md.tmpl`, `investigate/SKILL.md.tmpl`).

A template file is valid Markdown with two additions:

1. **YAML frontmatter** at the top (between `---` delimiters) declaring metadata.
2. **`{{PLACEHOLDER}}`** tokens anywhere in the body that get replaced at build time.

Example (simplified):

```markdown
---
name: investigate
preamble-tier: 2
version: 1.0.0
description: |
  Systematic debugging with root cause investigation.
allowed-tools:
  - Bash
  - Read
  - Edit
---

{{PREAMBLE}}

# Systematic Debugging

## Iron Law

**NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST.**

...skill-specific content...

{{TEST_FAILURE_TRIAGE}}
```

Everything between `{{` and `}}` is a placeholder name. The build system looks up that
name in a registry and replaces it with the output of a TypeScript function.

### The build script: `scripts/gen-skill-docs.ts`

This is the main entry point. Running `bun run gen:skill-docs` executes this file.

Here's what it does, step by step:

```
1. Find all SKILL.md.tmpl files
   └── Uses discover-skills.ts to scan root + one level of subdirs

2. For each template file:
   a. Read the file contents (raw string)
   b. Parse the YAML frontmatter to extract:
      - skill name
      - preamble-tier (1-4)
      - benefits-from (prerequisite skills)
   c. Build a "context" object with this metadata
   d. Find every {{WORD}} in the content
   e. For each {{WORD}}, look up the resolver function and call it
   f. Replace {{WORD}} with the function's return value (a string of Markdown)
   g. Prepend a "this file is auto-generated" header
   h. Write the result to SKILL.md (same directory, minus .tmpl extension)

3. Print a token budget summary (how many lines/tokens each skill uses)
```

The core replacement logic is a single regex:

```typescript
content = tmplContent.replace(/\{\{(\w+)\}\}/g, (match, name) => {
    const resolver = RESOLVERS[name];
    if (!resolver) throw new Error(`Unknown placeholder {{${name}}}`);
    return resolver(ctx);
});
```

In Python terms, this is equivalent to:

```python
import re

def process_template(content, ctx):
    def replacer(match):
        name = match.group(1)
        resolver = RESOLVERS[name]
        return resolver(ctx)
    return re.sub(r'\{\{(\w+)\}\}', replacer, content)
```

### The resolver registry: `scripts/resolvers/index.ts`

This is a dictionary (Python: `dict`) mapping placeholder names to functions:

```typescript
export const RESOLVERS: Record<string, (ctx: TemplateContext) => string> = {
    PREAMBLE:             generatePreamble,
    BASE_BRANCH_DETECT:   generateBaseBranchDetect,
    BROWSE_SETUP:         generateBrowseSetup,
    TEST_FAILURE_TRIAGE:  generateTestFailureTriage,
    DESIGN_METHODOLOGY:   generateDesignMethodology,
    // ... 30+ more entries
};
```

Python equivalent:

```python
RESOLVERS: dict[str, Callable[[TemplateContext], str]] = {
    "PREAMBLE":           generate_preamble,
    "BASE_BRANCH_DETECT": generate_base_branch_detect,
    "BROWSE_SETUP":       generate_browse_setup,
    # ...
}
```

Each function takes a `TemplateContext` and returns a string. That string is raw
Markdown that gets inserted where the `{{PLACEHOLDER}}` was.

### The context object: `scripts/resolvers/types.ts`

Every resolver function receives this context:

```typescript
interface TemplateContext {
    skillName: string;         // e.g., "ship", "investigate"
    tmplPath: string;          // full filesystem path to the .tmpl file
    benefitsFrom?: string[];   // prerequisite skills, e.g., ["office-hours"]
    host: Host;                // "claude" or "codex"
    paths: HostPaths;          // filesystem paths for the target host
    preambleTier?: number;     // 1-4, controls which preamble sections appear
}
```

Python equivalent:

```python
@dataclass
class TemplateContext:
    skill_name: str
    tmpl_path: str
    benefits_from: list[str] | None
    host: Literal["claude", "codex"]
    paths: HostPaths
    preamble_tier: int | None  # 1-4
```

The `HostPaths` struct lets the same template produce output with different filesystem
paths depending on whether the target is Claude Code or OpenAI Codex:

```typescript
const HOST_PATHS = {
    claude: {
        skillRoot:      '~/.claude/skills/gstack',
        binDir:         '~/.claude/skills/gstack/bin',
        // ...
    },
    codex: {
        skillRoot:      '$GSTACK_ROOT',
        binDir:         '$GSTACK_BIN',
        // ...
    },
};
```

### The resolver modules: `scripts/resolvers/*.ts`

The actual content-generation functions are organized by domain:

| File | What it generates | Key functions |
|------|-------------------|---------------|
| `preamble.ts` | The shared preamble (session setup, voice, philosophy) | `generatePreamble`, `generateTestFailureTriage` |
| `browse.ts` | Browser CLI command reference, snapshot flags | `generateCommandReference`, `generateSnapshotFlags` |
| `design.ts` | Design review methodology, AI slop detection | `generateDesignMethodology`, `generateDesignHardRules` |
| `review.ts` | Review dashboards, adversarial steps, plan audits | `generateReviewDashboard`, `generateAdversarialStep` |
| `testing.ts` | Test bootstrap, coverage audit diagrams | `generateTestBootstrap`, `generateTestCoverageAuditShip` |
| `utility.ts` | Slug detection, base branch detect, deploy bootstrap | `generateBaseBranchDetect`, `generateDeployBootstrap` |
| `constants.ts` | Shared constants (AI slop blacklist, litmus checks) | Exported arrays, not functions |
| `codex-helpers.ts` | Codex-specific frontmatter transforms | `transformFrontmatter`, `generateOpenAIYaml` |
| `types.ts` | TypeScript type definitions | `TemplateContext`, `HostPaths` |

---

## The Preamble Tier System

The most sophisticated resolver is `generatePreamble`. It doesn't just return static
text. It **composes** different sections based on the skill's `preamble-tier` setting.

Think of it as a layer cake. Higher tiers include everything from lower tiers plus
additional sections:

```
Tier 1 (lightweight skills: browse, benchmark, setup)
├── Session setup bash (update check, session tracking, telemetry)
├── Upgrade check instructions
├── Completeness intro (one-time "Boil the Lake" pitch)
├── Telemetry opt-in prompt
├── Proactive behavior prompt
├── Voice directive (trimmed — just tone rules)
├── Contributor mode
└── Completion status protocol + telemetry logging

Tier 2 (mid-complexity: investigate, retro, canary, cso)
├── Everything from Tier 1
├── Voice directive (FULL — Garry Tan's builder philosophy, 2 pages)
├── AskUserQuestion format standard
└── Completeness Principle (effort tables, scoring guide)

Tier 3 (complex workflows: autoplan, codex, office-hours, plan reviews)
├── Everything from Tier 2
├── Repo Ownership (solo vs collaborative handling)
└── Search Before Building (three-layer knowledge, eureka logging)

Tier 4 (mission-critical: ship, review, qa, design-review)
├── Everything from Tier 3
└── (Same as Tier 3 — TEST_FAILURE_TRIAGE is a separate placeholder, not in preamble)
```

The composition logic in Python terms:

```python
def generate_preamble(ctx: TemplateContext) -> str:
    tier = ctx.preamble_tier or 4

    sections = [
        generate_preamble_bash(ctx),    # always
        generate_upgrade_check(ctx),     # always
        generate_lake_intro(),           # always
        generate_telemetry_prompt(ctx),  # always
        generate_proactive_prompt(ctx),  # always
        generate_voice_directive(tier),  # content varies by tier
    ]

    if tier >= 2:
        sections += [generate_ask_user_format(ctx), generate_completeness_section()]

    if tier >= 3:
        sections += [generate_repo_mode_section(), generate_search_before_building(ctx)]

    sections += [
        generate_contributor_mode(),     # always
        generate_completion_status(),    # always
    ]

    return "\n\n".join(sections)
```

Each `generate_*` function returns a multi-line Markdown string. Some are static (just
return a hardcoded string). Others use the context — for example, `generate_voice_directive`
returns a short version for tier 1 and the full 2-page version for tier 2+.

---

## How browse Commands Become Documentation

This is the most interesting resolver because it reads **live source code** to generate
docs. The browse CLI defines its commands in `browse/src/commands.ts`:

```typescript
// In browse/src/commands.ts (source of truth)
export const COMMAND_DESCRIPTIONS = {
    goto:     { description: "Navigate to URL", category: "Navigation", usage: "goto <url>" },
    snapshot: { description: "Take a screenshot", category: "Visual", usage: "snapshot [options]" },
    click:    { description: "Click an element", category: "Interaction", usage: "click <selector>" },
    // ... 30+ more commands
};
```

The `generateCommandReference` resolver in `browse.ts` **imports this object directly**
and transforms it into a Markdown table:

```typescript
import { COMMAND_DESCRIPTIONS } from '../../browse/src/commands';

export function generateCommandReference(): string {
    // Group commands by category
    const groups = new Map();
    for (const [cmd, meta] of Object.entries(COMMAND_DESCRIPTIONS)) {
        const list = groups.get(meta.category) || [];
        list.push({ command: cmd, description: meta.description });
        groups.set(meta.category, list);
    }

    // Render each group as a Markdown table
    const sections = [];
    for (const category of ['Navigation', 'Reading', 'Interaction', ...]) {
        sections.push(`### ${category}`);
        sections.push('| Command | Description |');
        sections.push('|---------|-------------|');
        for (const cmd of groups.get(category)) {
            sections.push(`| \`${cmd.command}\` | ${cmd.description} |`);
        }
    }
    return sections.join('\n');
}
```

This means: add a new command to `commands.ts`, run `bun run gen:skill-docs`, and every
skill that uses `{{COMMAND_REFERENCE}}` gets updated documentation automatically.

The same pattern applies to `SNAPSHOT_FLAGS` — the snapshot option metadata lives in
`browse/src/snapshot.ts` and gets pulled into docs at build time.

---

## Multi-Host Output (Claude vs Codex)

The build script can target two "hosts":

```bash
bun run gen:skill-docs              # default: generates for Claude Code
bun run gen:skill-docs --host codex # generates for OpenAI Codex
```

When targeting Codex, the script makes several transformations:

### 1. Output path changes

Claude: `ship/SKILL.md` (next to the template)
Codex: `.agents/skills/gstack-ship/SKILL.md` (in the Codex agents directory)

### 2. Frontmatter is stripped

Claude's frontmatter has `allowed-tools`, `hooks`, `version`, `preamble-tier`. Codex
doesn't understand these. The `transformFrontmatter` function strips everything except
`name` and `description`, and enforces Codex's 1024-char description limit.

### 3. Filesystem paths are rewritten

Every hardcoded `~/.claude/skills/gstack` path in the generated content is replaced
with `$GSTACK_ROOT` (a shell variable that Codex resolves at runtime).

### 4. Hook safety is inlined

Claude Code has a hooks system (PreToolUse hooks that run shell scripts before certain
tools execute). Codex doesn't. So when building for Codex, the script reads the hook
definitions from the template's frontmatter, generates a prose "Safety Advisory"
paragraph describing what the hooks would have done, and inserts it at the top of the
skill body. The safety guidance becomes prose instructions rather than enforced hooks.

### 5. OpenAI metadata is generated

Each Codex skill also gets an `agents/openai.yaml` file with display name and short
description, which Codex uses for its skill discovery UI.

---

## The Dry-Run / Freshness Check

Running with `--dry-run` generates everything in memory but doesn't write files.
Instead, it compares the generated content against the existing file on disk:

```bash
bun run gen:skill-docs --dry-run
# Output:
# FRESH: ship/SKILL.md
# FRESH: review/SKILL.md
# STALE: investigate/SKILL.md    ← template changed, .md not regenerated
```

If any file is stale, the process exits with code 1. CI uses this to block merges
where someone edited a `.tmpl` file but forgot to regenerate.

---

## Shared Constants

Some data is shared across multiple resolvers. The `constants.ts` file exports arrays
used by design-related resolvers:

```typescript
// constants.ts
export const AI_SLOP_BLACKLIST = [
    'Purple/violet/indigo gradient backgrounds',
    'The 3-column feature grid',
    'Icons in colored circles',
    // ... 10 anti-patterns total
];

export const OPENAI_HARD_REJECTIONS = [
    'Generic SaaS card grid as first impression',
    // ... 7 rejection criteria
];

export const OPENAI_LITMUS_CHECKS = [
    'Brand/product unmistakable in first screen?',
    // ... 7 yes/no tests
];
```

Multiple resolvers (`DESIGN_METHODOLOGY`, `DESIGN_HARD_RULES`, `DESIGN_OUTSIDE_VOICES`)
import these arrays and format them differently depending on their output context (as a
numbered list, as a scorecard, as evaluation criteria).

There's also a shared `codexErrorHandling(feature)` function that generates standardized
error-handling prose for any resolver that invokes Codex:

```typescript
export function codexErrorHandling(feature: string): string {
    return `**Error handling:** All errors are non-blocking — the ${feature} is informational.
- Auth failure: note and skip
- Timeout: note and skip
- Empty response: note and skip`;
}
```

---

## Template Discovery

The `discover-skills.ts` module finds all templates. It's simple — no recursive
traversal, no glob patterns:

```typescript
function discoverTemplates(root: string): Array<{ tmpl: string; output: string }> {
    // Check root directory
    // Check each immediate subdirectory (one level deep)
    // Look for SKILL.md.tmpl in each
    // Return list of { tmpl: "ship/SKILL.md.tmpl", output: "ship/SKILL.md" }
}
```

This means skills must be top-level directories. You can't nest a skill inside another
skill's directory.

---

## The Token Budget

After generating all files, the build script prints a summary showing how many lines
and approximate tokens each skill consumes:

```
Token Budget (claude host)
════════════════════════════════════════════════════════════
  ship                           520 lines  ~12400 tokens
  autoplan                       480 lines  ~11500 tokens
  cso                            410 lines  ~10200 tokens
  review                         280 lines   ~7000 tokens
  investigate                    150 lines   ~3800 tokens
  ...
────────────────────────────────────────────────────────────
  TOTAL                         4200 lines  ~98000 tokens
```

This matters because every token in a SKILL.md file consumes context window space when
the agent reads it. Skills that are too large crowd out the user's actual code and
conversation. The token budget makes bloat visible.

---

## Workflow Summary

Here's the complete flow when a developer modifies skill documentation:

```
Developer edits ship/SKILL.md.tmpl
         │
         ▼
Developer runs: bun run gen:skill-docs
         │
         ▼
gen-skill-docs.ts finds all *.tmpl files (discover-skills.ts)
         │
         ▼
For each template:
  1. Read the .tmpl file
  2. Parse frontmatter (name, tier, benefits-from)
  3. Build TemplateContext
  4. Regex: find every {{WORD}}
  5. Look up RESOLVERS[WORD] → call the function with context
  6. Replace {{WORD}} with the returned Markdown string
  7. Add "auto-generated" header
  8. Write to SKILL.md
         │
         ▼
Developer commits BOTH the .tmpl AND the generated .md
         │
         ▼
CI runs gen:skill-docs --dry-run to verify freshness
```

**The golden rule:** Never edit a `SKILL.md` file directly. Edit the `.tmpl` template,
run the generator, commit both files. If you edit the `.md` directly, the next person
to run the generator will overwrite your changes.

---

## Key Differences from a Python Template System

| Aspect | Python (Jinja2) | gstack |
|--------|-----------------|--------|
| Template language | Full (loops, ifs, filters, inheritance) | None (just `{{WORD}}` replacement) |
| Logic location | Split between template and context | 100% in resolver functions |
| Composition | Template inheritance (`{% extends %}`) | Function composition (tier system) |
| Runtime | Interpreted at request time | Pre-compiled at build time |
| Engine | Jinja2, Mako, Django templates | Raw regex (`/\{\{(\w+)\}\}/g`) |
| Type safety | None (runtime errors) | TypeScript (compile-time type checking) |
| Output format | Usually HTML | Always Markdown |

The simplicity is intentional. The templates are just Markdown with holes. All the
interesting logic (conditional sections, tier-based composition, source-code-derived
docs) lives in TypeScript functions where it can be tested, typed, and debugged with
standard developer tools.

---

## How to Add a New Shared Component

1. **Write the resolver function** in the appropriate `scripts/resolvers/*.ts` file:

```typescript
export function generateMyNewComponent(ctx: TemplateContext): string {
    return `## My New Section

This section does ${ctx.skillName}-specific things.

\`\`\`bash
${ctx.paths.binDir}/some-command
\`\`\``;
}
```

2. **Register it** in `scripts/resolvers/index.ts`:

```typescript
import { generateMyNewComponent } from './utility';

export const RESOLVERS = {
    // ...existing entries...
    MY_NEW_COMPONENT: generateMyNewComponent,
};
```

3. **Use it** in any `.tmpl` file:

```markdown
{{MY_NEW_COMPONENT}}
```

4. **Regenerate:**

```bash
bun run gen:skill-docs
```

5. **Commit** both the `.tmpl` changes and the regenerated `.md` files.
