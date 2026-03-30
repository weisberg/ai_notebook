"""
Default templates for AI agent artifacts.
"""

CLAUDE_MD_TEMPLATE = """\
# {project_name}

## Project Overview
{overview}

## Architecture
{architecture}

## Development Commands
```bash
# Install dependencies
{install_cmd}

# Run development server
{dev_cmd}

# Run tests
{test_cmd}
```

## Code Style
{code_style}

## Key Conventions
{conventions}
"""

SYSTEM_PROMPT_TEMPLATE = """\
You are {agent_name}, {agent_role}.

# Core Responsibilities
{responsibilities}

# Behavior Guidelines
{guidelines}

# Constraints
{constraints}

# Output Format
{output_format}
"""

SKILL_TEMPLATE = """\
---
description: {description}
---

{body}
"""

MEMORY_TEMPLATE = """\
---
name: {name}
description: {description}
type: {memory_type}
---

{content}
"""

SETTINGS_TEMPLATE = """\
{{
  "permissions": {{
    "allow": {allow_list},
    "deny": {deny_list}
  }},
  "hooks": {{
    "PreToolUse": {pre_tool_hooks},
    "PostToolUse": {post_tool_hooks},
    "Stop": {stop_hooks}
  }},
  "env": {{
{env_vars}
  }}
}}
"""

MCP_CONFIG_TEMPLATE = """\
{{
  "mcpServers": {{
    "{server_name}": {{
      "type": "{transport_type}",
      "command": "{command}",
      "args": {args},
      "env": {{
{env_vars}
      }}
    }}
  }}
}}
"""

HOOK_TEMPLATE = """\
{{
  "matcher": "{matcher}",
  "hooks": [
    {{
      "type": "command",
      "command": "{command}"
    }}
  ]
}}
"""
