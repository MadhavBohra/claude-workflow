#!/usr/bin/env python3
"""PreToolUse guard for Bash commands.

Reads the hook payload (JSON) on stdin. Exits 2 with a message on stderr to
block the command; exits 0 to allow it. Any internal error allows the command:
a broken guard must never stop work.

Blocks:
  1. `git commit` when the changes being committed contain a likely secret.
  2. Force-pushes that target main or master.
  3. Recursive deletes of the filesystem root or the home directory.

Set FLOW_GUARD=off to disable.
"""

import json
import os
import re
import shlex
import subprocess
import sys

SECRET_PATTERNS = [
    ("AWS access key ID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("private key", re.compile(r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b")),
    ("OpenAI API key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b")),
    ("Stripe live key", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{20,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
]

SEPARATORS = {"&&", "||", ";", "|", "&"}
PROTECTED_BRANCHES = {"main", "master"}


def split_commands(command):
    """Split a shell line into simple commands, each a list of words."""
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        tokens = command.split()
    commands, current = [], []
    for tok in tokens:
        if tok in SEPARATORS:
            if current:
                commands.append(current)
            current = []
        else:
            current.append(tok)
    if current:
        commands.append(current)
    return commands


def git_subcommand(words):
    """Return (subcommand, args, cwd_override) if words is a git call, else None."""
    i = 0
    while i < len(words) and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[i]):
        i += 1  # leading VAR=value assignments
    if i >= len(words) or os.path.basename(words[i]) != "git":
        return None
    i += 1
    cwd = None
    while i < len(words) and words[i].startswith("-"):
        if words[i] == "-C" and i + 1 < len(words):
            cwd = words[i + 1]
            i += 2
        elif words[i] in ("-c", "--git-dir", "--work-tree") and i + 1 < len(words):
            i += 2
        else:
            i += 1
    if i >= len(words):
        return None
    return words[i], words[i + 1:], cwd


def scan_for_secrets(diff_text):
    """Return labels of secret patterns found on added lines of a diff."""
    found = []
    for line in diff_text.splitlines():
        if not line.startswith("+") or line.startswith("+++"):
            continue
        for label, pattern in SECRET_PATTERNS:
            if label not in found and pattern.search(line):
                found.append(label)
    return found


def check_commit(args, cwd):
    diff_cmd = ["git", "diff", "--cached", "--no-color", "-U0"]
    if any(a == "--all" or (a.startswith("-") and not a.startswith("--") and "a" in a) for a in args):
        diff_cmd = ["git", "diff", "HEAD", "--no-color", "-U0"]
    try:
        out = subprocess.run(
            diff_cmd, cwd=cwd, capture_output=True, text=True, timeout=10, errors="replace"
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    found = scan_for_secrets(out.stdout)
    if found:
        return (
            "flow guard: commit blocked - the staged changes appear to contain: "
            + ", ".join(found)
            + ". Remove the secret (use an environment variable or secret manager), "
            "unstage it, and rotate it if it was ever real. "
            "If this is a false positive, tell the user and let them commit it themselves."
        )
    return None


def check_push(args):
    force = any(
        a in ("-f", "--force", "--force-with-lease", "--mirror")
        or a.startswith("--force-with-lease=")
        or a.startswith("--force-if-includes")
        or (a.startswith("-") and not a.startswith("--") and "f" in a)
        for a in args
    )
    positional = [a for a in args if not a.startswith("-")]
    refspecs = positional[1:]  # first positional is the remote
    plus_protected = False
    targets_protected = False
    for spec in refspecs:
        forced = spec.startswith("+")
        dest = spec.lstrip("+").split(":")[-1]
        dest = dest[len("refs/heads/"):] if dest.startswith("refs/heads/") else dest
        if dest in PROTECTED_BRANCHES:
            targets_protected = True
            plus_protected = plus_protected or forced
    if plus_protected or (force and targets_protected):
        return (
            "flow guard: force-push to a protected branch (main/master) blocked. "
            "Push to a feature branch and open a pull request, or ask the user to run it themselves."
        )
    return None


def check_rm(words):
    if not words or os.path.basename(words[0]) not in ("rm",):
        return None
    flags = [w for w in words[1:] if w.startswith("-")]
    recursive = any(
        f in ("--recursive",) or (not f.startswith("--") and ("r" in f or "R" in f)) for f in flags
    )
    if not recursive:
        return None
    home = os.path.expanduser("~").rstrip("/")
    dangerous = {"/", "/*", "~", "~/", "~/*", "$HOME", "$HOME/", "$HOME/*", "${HOME}", home, home + "/", home + "/*"}
    for target in (w for w in words[1:] if not w.startswith("-")):
        if target in dangerous:
            return f"flow guard: recursive delete of '{target}' blocked."
    return None


def evaluate(command, cwd):
    """Return a block message, or None to allow."""
    for words in split_commands(command):
        if words and words[0] in ("sudo", "command", "exec", "time", "nohup"):
            words = words[1:]
        message = check_rm(words)
        if message:
            return message
        git = git_subcommand(words)
        if not git:
            continue
        sub, args, cwd_override = git
        run_dir = cwd
        if cwd_override:
            run_dir = cwd_override if os.path.isabs(cwd_override) else os.path.join(cwd or ".", cwd_override)
        if sub == "commit":
            message = check_commit(args, run_dir)
        elif sub == "push":
            message = check_push(args)
        if message:
            return message
    return None


def main():
    if os.environ.get("FLOW_GUARD", "").lower() in ("off", "0", "false"):
        return 0
    try:
        payload = json.load(sys.stdin)
        if payload.get("tool_name") != "Bash":
            return 0
        command = (payload.get("tool_input") or {}).get("command") or ""
        message = evaluate(command, payload.get("cwd") or os.getcwd())
    except Exception:  # fail open
        return 0
    if message:
        print(message, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
