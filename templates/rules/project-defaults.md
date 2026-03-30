---
name: Project Defaults
type: rule
scope: unconditional
description: Universal project defaults — language, package manager, build/test/lint commands, CI requirements.
source: RULES.md
---

# Project Defaults

- Language: TypeScript strict mode
- Package manager: pnpm (never npm or yarn)
- Build: `pnpm build`
- Test: `pnpm test`
- Lint: `pnpm lint`
- All commits must pass CI before merge
