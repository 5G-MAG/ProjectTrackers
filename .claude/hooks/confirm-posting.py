#!/usr/bin/env python3
# PreToolUse hook for Bash: any command that would post, move, close or push asks the person first (nothing leaves the machine unconfirmed)
import json, re, sys

OUTWARD = [
    (r'--apply\b', 'a tool run with --apply (posts or moves cards)'),
    (r'\bgh\s+(issue|pr)\s+(comment|close|reopen|edit|create|merge|review)\b', 'a GitHub issue or pull request change'),
    (r'\bgh\s+project\s+(item-edit|item-add|item-archive|item-delete|edit|field-)', 'a board change'),
    (r'\bgh\s+api\b.*(-X|--method)[ =]*(POST|PUT|PATCH|DELETE)\b', 'a GitHub API write'),
    (r'\bgh\s+api\b.*\bgraphql\b.*mutation', 'a GitHub GraphQL mutation'),
    (r'\bgit\s+push\b', 'a push'),
]

try:
    cmd = (json.load(sys.stdin).get('tool_input') or {}).get('command') or ''
except Exception:
    sys.exit(0)
for pattern, what in OUTWARD:
    if re.search(pattern, cmd, re.S):
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'ask',
              'permissionDecisionReason': f'card-audit: {what}. Confirm only if the person said go for exactly this.'}}))
        break
