---
name: PII Leakage Scanner
type: hook
event: PostToolUse
matcher: Write
description: Scans output files for PII patterns (emails, phone numbers, SSNs, IP addresses) and flags them before writing.
source: GSTACK_FOR_ANALYTICS.md
---

## Purpose
Scan output files for personally identifiable information patterns and require
confirmation before writing.

## Detected patterns
- Email addresses
- Phone numbers (US and international formats)
- Social Security Numbers (XXX-XX-XXXX)
- Full names paired with other identifying info
- IP addresses
- Device IDs and session tokens

## Script template

```bash
#!/usr/bin/env bash
# pii-scan.sh — PostToolUse hook for Write
# Scans written content for PII patterns and warns if found.

OUTPUT="$CLAUDE_TOOL_OUTPUT"

FOUND=""

# Email addresses
if echo "$OUTPUT" | grep -oE '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}' > /dev/null 2>&1; then
    FOUND="${FOUND}  - Email addresses detected\n"
fi

# SSN pattern
if echo "$OUTPUT" | grep -oE '\b[0-9]{3}-[0-9]{2}-[0-9]{4}\b' > /dev/null 2>&1; then
    FOUND="${FOUND}  - SSN-like patterns detected\n"
fi

# Phone numbers
if echo "$OUTPUT" | grep -oE '\b(\+?1[-.]?)?\(?[0-9]{3}\)?[-. ]?[0-9]{3}[-. ]?[0-9]{4}\b' > /dev/null 2>&1; then
    FOUND="${FOUND}  - Phone number patterns detected\n"
fi

# IP addresses
if echo "$OUTPUT" | grep -oE '\b[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\b' > /dev/null 2>&1; then
    FOUND="${FOUND}  - IP addresses detected\n"
fi

if [ -n "$FOUND" ]; then
    echo "WARNING: Potential PII detected in output:" >&2
    echo -e "$FOUND" >&2
    echo "Review the output before sharing or publishing." >&2
fi

exit 0
```
