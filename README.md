<!-- Created by 11Hopem -->
# Wake Up For Work — Autonomous macOS Wake & AI Prompt Continuity Daemon

<p align="center">
  <img src="assets/images/logo.svg" alt="Wake Up For Work Logo" width="160" height="160" />
</p>

<p align="center">
  <a href="https://github.com/umutocguder/wake-up-for-work/actions"><img src="https://img.shields.io/badge/CI%2FCD-Passing-brightgreen?style=flat-square" alt="Build Status"></a>
  <a href="https://github.com/umutocguder/wake-up-for-work"><img src="https://img.shields.io/badge/Tests-100%25%20Passed-success?style=flat-square" alt="Tests"></a>
  <a href="https://11hopem.com"><img src="https://img.shields.io/badge/Built%20by-11Hopem-blue?style=flat-square" alt="Author"></a>
  <a href="https://apple.com/macos"><img src="https://img.shields.io/badge/macOS-LaunchAgent-orange?style=flat-square&logo=apple" alt="macOS Daemon"></a>
  <a href="https://github.com/umutocguder/wake-up-for-work"><img src="https://img.shields.io/badge/Cycle-Every%205%20Hours-blueviolet?style=flat-square" alt="Interval"></a>
</p>

---

## 1. Project Overview & Vision

**Wake Up For Work** is an autonomous macOS power management utility and AI prompt continuity daemon. Engineered specifically for developers managing long-running agent workflows, it automatically revives the Mac from sleep every 5 hours (18,000 seconds), detects interrupted or pending AI prompts across **Claude Code**, **OpenClaw**, and **Antigravity / Gemini CLI**, and continues execution to completion without human intervention.

---

## 2. Live Links & Project Registry

- **GitHub Repository:** [https://github.com/umutocguder/wake-up-for-work](https://github.com/umutocguder/wake-up-for-work)
- **Antigravity IDE Project ID:** `5a5f7f8b-6773-4f64-a44b-be6f60c912db`
- **Daemon Identifier:** `com.11hopem.wake-up-for-work`
- **Official Brand Domain:** [https://11hopem.com](https://11hopem.com)

---

## 3. Real-World Execution Context

- **Target Operating System:** macOS Darwin 27.2+ (Apple Silicon arm64)
- **Primary Operator:** Umut Öçgüder (`umutocgdr@gmail.com`)
- **Workspace Location:** `/Users/umut/mycodespaces/wake-up-for-work`
- **Execution Cadence:** Every 5 hours (`18,000` seconds interval) or on demand.

---

## 4. Key Features & Interactive Capabilities

1. **Autonomous Wake Alarms (`pmset`):**
   - Automatically calculates future wake timestamps at 5-hour increments and registers hardware wake alarms via `pmset schedule wake`.
2. **AI Prompt Resumption & Continuity:**
   - Inspects active and halted AI agent processes (`claude`, `openclaw`, `gemini`, `cline`).
   - Checks persistent task queues for interrupted instructions and automatically dispatches continuation triggers.
3. **Display & System Sleep Shield (`caffeinate`):**
   - Asserts system wakefulness (`caffeinate -dims`) during prompt resumption, preventing premature re-sleep while the AI model is thinking or running tools.
4. **Structured History Ledger:**
   - Every cycle records active process counts, resumed tasks, and next scheduled wake timestamps into `data/wake_cycles.jsonl`.

---

## 5. Architecture & Directory Layout

```
/Users/umut/mycodespaces/wake-up-for-work/
├── assets/
│   └── images/
│       └── logo.svg             # Custom 11Hopem vector identity
├── src/
│   ├── wake_scheduler.py        # pmset power management engine
│   ├── agent_watcher.py         # AI process & interrupted task inspector
│   └── caffeinate_service.py    # Display and system wakefulness assertions
├── scripts/
│   ├── run_cycle.py             # 5-hour cycle executor & logger
│   └── backup.py                # SHA-256 rotating backup engine
├── tests/
│   └── test_wake_scheduler.py   # Automated unit test suite (100% pass)
├── com.11hopem.wake-up-for-work.plist # macOS launchd agent specification
├── .github/
│   └── workflows/
│       └── ci-cd.yml            # Automated CI/CD Actions pipeline
├── AGENTS.md                    # Architecture & rules blueprint
├── CLAUDE.md                    # Claude Code mirror link
├── WORKLOG.md                   # AI handoff activity log
├── README.md                    # Public reference & user manual
├── package.json                 # Script definitions
└── .gitignore                   # Secrets & internal AI file shield
```

---

## 6. Security & Confidentiality Shield

- **Strict Isolation (Rule 1):** Zero access or interaction with corporate directories (`/Users/umut/intetra/*`).
- **Secrets Protection:** No API keys, passwords, or personal credentials stored in repository code; environment variables and secrets are strictly ignored.
- **Local Data Custody:** All cycle logs and task tracking records remain 100% on local disk storage.

---

## 7. Firebase Telemetry & Local Custody

- In accordance with personal project telemetry standards, error handling and status heartbeats are safeguarded with local non-blocking try/catch logic.
- Local audit logs are recorded in structured JSON Lines format, ensuring 100% data custody on the host machine.

---

## 8. Autonomous Backup Engine (Rule 17)

The project includes an automated backup mechanism that archives source files and configurations into rotating zip snapshots with SHA-256 cryptographic checksums:

```bash
python3 scripts/backup.py
```

Backups are logged to `data/backups/backup_ledger.jsonl` with automatic rotation maintaining the most recent snapshots.

---

## 9. Installation, Testing & Quality Commands

```bash
# Clone the repository
git clone https://github.com/umutocguder/wake-up-for-work.git
cd wake-up-for-work

# Run automated tests (100% pass guarantee)
python3 -m unittest discover -s tests

# Run manual wake and continuation cycle
python3 scripts/run_cycle.py

# Inspect active power schedules
pmset -g sched

# Install LaunchAgent (optional for automatic 5h background service)
cp com.11hopem.wake-up-for-work.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.11hopem.wake-up-for-work.plist
```

---

## 10. Attribution & Legal

Created by **[11Hopem](https://11hopem.com)**  
Copyright (c) 2026 11Hopem. All rights reserved.  
Licensed under 11Hopem Proprietary License.
