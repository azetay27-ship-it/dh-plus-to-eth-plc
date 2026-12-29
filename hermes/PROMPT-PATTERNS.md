# Hermes Prompt Patterns — Migration from DH+ to Ethernet PLC

Copy-paste prompts to keep sessions fast, consistent, and grounded across local files, GitHub, and Obsidian.

## 1. Start a Session
```text
Load skill dh-plus-to-eth-plc. Read /home/aeize/Projects/dh-plus-to-eth-plc/HANDOFF.md and /home/aeize/Projects/dh-plus-to-eth-plc/AGENTS.md, check git status, and summarize current state + proposed next step in 5 bullets before making changes.
```

## 2. Investigate Without Touching Anything
```text
Read-only investigation on dh-plus-to-eth-plc: inspect <target/files>, separate observed facts from hypotheses, and write findings to /home/aeize/Projects/dh-plus-to-eth-plc/docs/<topic>.md without modifying code or live systems.
```

## 3. End-of-Session Sync (Repo + Skill + Obsidian)
```text
Wrap up this session for dh-plus-to-eth-plc:
1. Update /home/aeize/Projects/dh-plus-to-eth-plc/HANDOFF.md with what changed, what was verified, and exact next steps.
2. If we learned any durable rule or gotcha, add it concisely to /home/aeize/Projects/dh-plus-to-eth-plc/hermes/skill/SKILL.md.
3. Create a brief work log in Obsidian at NILIT/02-Logs/YYYY-MM-DD-dh-plus-to-eth-plc-<topic>.md and link it from /home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md.
4. Show git status and diff summary (do not push until I confirm).
```

## 4. Prepare a Delegation Brief
```text
Fill out /home/aeize/Projects/dh-plus-to-eth-plc/hermes/DELEGATION-BRIEF.md for <task> with exact starting files, deliverables, guardrails, and verification checks so I can hand it to another agent.
```
