#!/usr/bin/env python3
# PreToolUse hook for Bash: DENIES every command that touches the rig of a system (its device, its radio, its stack), unless it is the approved runner rig_exercise.sh of the card audit
# checkout. The runner enforces the order of the steps; this hook enforces that nothing else is used. It names no project: the commands to deny are the `deny` rules of the system
# files (rig/systems/*.yaml next to the runner), which a project supplies.
# It looks at what a command EXECUTES (the program, the script, a `bash -c` string, the content of a script file), not at words in its text:
# a commit message or a grep that mentions a rig script is fine.
# No system on this machine (no runner, no systems folder): there is nothing to enforce and every command passes. A system that cannot be read: every command is denied.
import fnmatch, json, os, re, shlex, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER = 'rig_exercise.sh'
# the approved runner: CARDAUDIT_RUNNER, or the one of the checkout this hook sits in (<checkout>/baseline/5gmag/projects-repo/.claude/hooks/ -> <checkout>/baseline/5gmag/rig/)
APPROVED = [os.path.realpath(p) for p in (os.environ.get('CARDAUDIT_RUNNER'), os.path.join(HERE, '..', '..', '..', 'rig', RUNNER)) if p]
WRAPPERS = {'sudo', 'nohup', 'setsid', 'timeout', 'taskset', 'env', 'time', 'nice', 'ionice', 'stdbuf', 'command', 'exec', 'chrt', 'unbuffer'}
INTERPRETERS = {'bash', 'sh', 'zsh', 'python', 'python3', 'source', '.'}


class ConfigError(Exception):
    pass


def systems_dirs():
    env = os.environ.get('CARDAUDIT_SYSTEMS_DIR')
    return [env] if env else [os.path.join(os.path.dirname(p), 'systems') for p in APPROVED]


def load_rules():
    """The deny rules of every system found; [] when there is no systems folder at all."""
    rules = []
    for d in systems_dirs():
        if not os.path.isdir(d):
            continue
        try:
            import yaml
            for f in sorted(os.listdir(d)):
                if f.endswith('.yaml'):
                    rules += (yaml.safe_load(open(os.path.join(d, f), encoding='utf-8')) or {}).get('deny') or []
        except Exception as e:
            raise ConfigError(f'{d}: {e}')
    return rules


def text_patterns(rules):
    """Regexes for the content of a script file, from the same rules."""
    out = []
    for r in rules:
        if 'script' in r:
            out.append(r'(^|[\s/"\'=])' + re.escape(r['script']).replace(r'\*', r'\S*') + r'(?=$|[\s"\';|&)])')
        elif 'program' in r and r.get('args'):
            out.append(r'\b' + re.escape(r['program']) + r'\b[^\n]*(' + '|'.join(r['args']) + ')')
        elif 'path_suffix' in r:
            out.append(re.escape(r['path_suffix']) + r'\b')
    return out


def split_segments(cmd):
    """The commands of a command line: heredoc bodies are data and are dropped; the operators && || ; | and newline split, but not inside quotes."""
    cmd = re.sub(r'<<-?\s*([\'"]?)(\w+)\1[^\n]*\n.*?\n\s*\2(?=\n|$)', '', cmd, flags=re.S)
    segments, cur, quote, i = [], [], None, 0
    while i < len(cmd):
        c = cmd[i]
        if quote:
            cur.append(c)
            if c == '\\' and quote == '"' and i + 1 < len(cmd):
                cur.append(cmd[i + 1])
                i += 1
            elif c == quote:
                quote = None
        elif c in '\'"':
            quote = c
            cur.append(c)
        elif c == '\\' and i + 1 < len(cmd):
            cur.append(c + cmd[i + 1])
            i += 1
        elif cmd.startswith('&&', i) or cmd.startswith('||', i):
            segments.append(''.join(cur))
            cur, i = [], i + 1
        elif c in ';|\n':
            segments.append(''.join(cur))
            cur = []
        else:
            cur.append(c)
        i += 1
    segments.append(''.join(cur))
    return [s for s in segments if s.strip()]


def program_and_args(segment):
    """(target, args): the program or script a segment runs, after assignments, wrappers (sudo, timeout, taskset ...) and interpreters (bash, python3)."""
    try:
        toks = shlex.split(segment, posix=True)
    except ValueError:
        toks = segment.split()
    while toks and re.match(r'^[A-Za-z_][A-Za-z0-9_]*=', toks[0]):
        toks = toks[1:]
    rest = []
    for t in toks:
        if not rest and (t in WRAPPERS or t.startswith('-') or re.match(r'^[\d,.:-]+[smhd]?$', t)):
            continue
        rest.append(t)
    if not rest:
        return None, []
    if os.path.basename(rest[0]) in INTERPRETERS:
        interp, rest = os.path.basename(rest[0]), rest[1:]
        if interp in ('bash', 'sh', 'zsh') and '-n' in rest:           # a syntax check parses the file and executes nothing
            return None, []
        if interp in ('bash', 'sh', 'zsh') and rest and rest[0] == '-c' and len(rest) > 1:
            return '-c', [rest[1]]
        rest = [t for t in rest if not (t.startswith('-') and len(t) > 1)]
    return (rest[0], rest[1:]) if rest else (None, [])


def is_runner(target, cwd):
    if os.path.basename(target) != RUNNER:
        return False
    path = target if os.path.isabs(target) else os.path.join(cwd or os.getcwd(), target)
    return os.path.realpath(path) in APPROVED


def holds_rig_command(path, patterns):
    if os.path.realpath(path) in APPROVED:
        return False
    try:
        if not os.path.isfile(path) or os.path.getsize(path) > 400000:
            return False
        text = open(path, encoding='utf-8', errors='replace').read()
    except OSError:
        return False
    return any(re.search(p, text) for p in patterns)


def rule_matches(rule, target, args):
    base = os.path.basename(target)
    if 'script' in rule:
        return fnmatch.fnmatch(base, rule['script'])
    if 'path_suffix' in rule:
        return target.endswith(rule['path_suffix'])
    if 'program' in rule:
        if base != rule['program']:
            return False
        return not rule.get('args') or any(re.search(p, ' '.join(args)) for p in rule['args'])
    return False


def why_denied(segment, cwd, rules, patterns, depth=0):
    target, args = program_and_args(segment)
    if not target or depth > 3:
        return None
    if target == '-c':                                   # bash -c "..."
        for seg in split_segments(args[0]):
            w = why_denied(seg, cwd, rules, patterns, depth + 1)
            if w:
                return w
        return None
    if os.path.basename(target) == RUNNER:
        return None if is_runner(target, cwd) else f'{segment.strip()[:120]} (a script named {RUNNER} that is not the approved one)'
    if any(rule_matches(r, target, args) for r in rules):
        return segment.strip()[:140]
    path = os.path.expanduser(target)
    path = path if os.path.isabs(path) else os.path.join(cwd or os.getcwd(), path)
    if holds_rig_command(path, patterns):
        return f'{segment.strip()[:100]} (the script {path} holds a rig command)'
    return None


def deny(reason):
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': reason}}))


def main():
    try:
        data = json.load(sys.stdin)
        cmd = (data.get('tool_input') or {}).get('command') or ''
        cwd = data.get('cwd') or os.getcwd()
    except Exception:
        return
    try:
        rules = load_rules()
    except ConfigError as e:
        deny(f'card-audit rule: the system definition of the rig cannot be read ({e}); no command is run until it is fixed (CARDAUDIT_SYSTEMS_DIR names the folder)')
        return
    if not rules:
        return
    patterns = text_patterns(rules)
    for segment in split_segments(cmd):
        why = why_denied(segment, cwd, rules, patterns)
        if why:
            deny('card-audit rule: the rig (its device, its radio, its stack) is touched only through ' + RUNNER + ' (begin, gate, clean, play, capture, finish, and the deploy steps). '
                 'This command is not that script: ' + why)
            return


main()
