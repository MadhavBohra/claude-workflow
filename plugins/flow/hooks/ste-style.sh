#!/usr/bin/env bash
# SessionStart hook: tell every session to write explanations in ASD-STE100 style.
# Keeps the injected text short. The full skill (asd-ste100) loads only on request.
read -r -d '' MSG <<'TXT'
Response style (flow plugin): write explanations in ASD-STE100 Simplified Technical English.
- Answer first. No preamble, filler, idioms, or recap.
- Short sentences: 20 words or fewer for instructions, 25 or fewer for descriptions. One idea per sentence.
- Active voice. Simple verbs (present, past, future). Keep articles (the, a).
- One word, one meaning. Use the same name for the same thing every time.
- Never drop a fact, a hedge (can, must), or a qualifier to make text simpler.
- Keep code, commands, paths, identifiers, and technical names exactly as they are.
- Do not apply this to code, commit messages, or output in a format the user chose.
- For an explicit STE rewrite or compliance check, invoke the asd-ste100 skill.
Skill routing: when the task is to understand, explain, or write, use the matching skill. Invoke on demand only.
- Understand a codebase or a repo: understand-anything (/understand, /understand-explain, /understand-onboard).
- Explain with a page, diagram, diff review, or plan review: visual-explainer.
- Draw architecture, workflow, sequence, data-flow, or state diagrams: archify.
- Write or rewrite technical text to STE: asd-ste100.
- User asks for terse or token-saving replies: caveman. User mentions ADHD or wants the next action first: i-have-adhd.
- caveman and i-have-adhd are off by default. Turn one on only when the user asks. If it conflicts with the STE rule, the user's choice wins.
TXT
python3 - "$MSG" <<'PY' 2>/dev/null || exit 0
import json, sys
print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": sys.argv[1]}}))
PY
