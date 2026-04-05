# Copilot Instructions for Automated Backup Scheduler

## Project Overview

This is a **cross-platform automated backup scheduler** that copies files from network share `Z:\` daily to local storage. The system enables non-admin Windows users to schedule backups reliably without Task Scheduler or WSL privileges.

**Architecture**: Bash backup script + Python time-monitoring scheduler + Windows Startup automation

---

## Core Components & Data Flow

### 1. **Backup Execution** (`backup_rede.bash`)
- **Purpose**: Copies files from network share to daily dated folders
- **Trigger**: Called by Python scheduler at 17:00
- **Key Behavior**:
  - Auto-detects mount point (`/z` on Git Bash, `/mnt/z` on WSL/Linux)
  - Creates daily folder: `/z/git/rotina/DD MMM` (e.g., "13 JAN")
  - Copies: `Caixa.xlsx` + all files from `Relatorios_e_Ficheiros/Relatorios`
  - Logs to: `/z/git/rotina/log/backup_YYYY-MM-DD.log`
- **Design Pattern**: Bash used for shell compatibility; supports both Windows (Git Bash) and Linux (WSL)

### 2. **Scheduler** (`backup_scheduler.py`)
- **Purpose**: Monitors system time and triggers backup at 17:00
- **Key Logic**:
  - Runs in infinite loop (30-second checks)
  - Prevents duplicate daily execution
  - Platform detection: adjusts paths for Windows vs Linux
  - Logs every check to: `/z/git/rotina/log/scheduler.log`
- **Design Choice**: Python used for reliability and cross-platform path handling

### 3. **Startup Chain**
- **Windows Startup** → `Agendador-Backup.lnk` (atalho in `%APPDATA%/Microsoft/Windows/Start Menu/Programs/Startup`)
- → `iniciar_agendador.bat` (launches Python in background)
- → `backup_scheduler.py` (monitors + executes)
- → `backup_rede.bash` (at 17:00 only)

---

## Critical Design Decisions

| Aspect | Decision | Why |
|--------|----------|-----|
| **No Admin Required** | Uses Startup folder instead of Task Scheduler | Users lack admin privileges |
| **Bash for file ops** | Used over Python's shutil | Better shell integration, network path handling |
| **Python for scheduling** | Not Batch/VBS | Better cross-platform, easier time logic |
| **30-sec intervals** | Not event-driven | Reliable on all Windows versions; simple implementation |
| **Git Bash default** | Not native CMD | Supports Unix paths, reusable across WSL |

---

## Project Conventions & Patterns

### Logging Pattern
**All scripts use consistent timestamp format**: `[YYYY-MM-DD HH:MM:SS] message`
- Append-only log files (never truncate)
- One log per day for backups; rolling log for scheduler
- Location: `/z/git/rotina/log/`

```python
# Standard logging pattern (Python)
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
msg = f"[{timestamp}] {message}"
with open(LOG_PATH, "a") as f:
    f.write(msg + "\n")
```

### Path Conventions
- **Windows native**: `z:\git\init_\analise_py\` (in batch/PS)
- **Unix-style** (in Python/Bash): `/z/git/...` (Git Bash) or `/mnt/z/...` (WSL)
- **Always detect** at runtime—don't hard-code mount points

### Error Handling
- **Non-fatal errors**: Log warning, continue execution (e.g., missing `Caixa.xlsx`)
- **Fatal errors**: Log, exit with code 1 (e.g., unresolved network path)
- **No user prompts** in background processes—only logs

---

## Key Files & Their Roles

| File | Type | Role | Modifiable? |
|------|------|------|-------------|
| `backup_rede.bash` | Script | Core backup logic | ✅ Yes (carefully) |
| `backup_scheduler.py` | Python | Scheduling engine | ✅ Yes (hour = 17) |
| `iniciar_agendador.bat` | Batch | Startup launcher | ⚠️ Minimal change |
| `backup_producao.py` | Python | Backup variant (production) | ✅ Yes (alternative) |
| `agendador_sem_admin.py` | Python | Silent background variant | ✅ Yes (alternative) |
| Documentation (*.txt) | Guides | User references | 📄 Reference only |

---

## Common Tasks & Commands

### Test Backup Execution (Manual)
```bash
bash /z/git/init_/analise_py/backup_rede.bash
```
→ Creates folder, copies files, logs result

### Run Scheduler Manually
```bash
cd /z/git/init_/analise_py
python backup_scheduler.py
# Ctrl+C to stop
```

### Check Logs
```bash
# Today's scheduler activity
tail -20 /z/git/rotina/log/scheduler.log

# Specific backup run
cat /z/git/rotina/log/backup_2026-01-13.log

# Folder structure created
ls -lh /z/git/rotina/ | grep JAN
```

### Adjust Scheduling Hour
Edit `backup_scheduler.py` line ~63:
```python
if now.hour == 17 and now.minute >= 0 and now.minute <= 2:  # Change 17 to desired hour
```

---

## External Dependencies

- **Python 3.x** (subprocess, time, datetime, pathlib modules—all stdlib)
- **Git Bash** (for `bash` command on Windows; provides `/z` mount)
- **Network access** to `Z:\` drive during execution
- **File permissions** to write to `/z/git/rotina/` folder

**No external packages required** (pure stdlib Python + basic bash)

---

## Troubleshooting Patterns

| Problem | Investigation | Solution |
|---------|---|----------|
| Backup not running at 17:00 | Check `scheduler.log` for timestamp entries | Verify PC was powered on; check `datetime.now()` |
| Files missing from backup | Check `backup_YYYY-MM-DD.log` for copy errors | Verify network path exists; check permissions |
| Folder not created | Check if script ran at all (look in scheduler log) | Verify Python process running; check `now.hour` logic |
| Scheduler not starting on login | Verify atalho exists in Startup folder | Re-run `criar_atalho_startup.ps1` or check file permissions |
| `agendador_sem_admin.py` fails | Check if hour is correct (line 38: should be 17, not 18) | Hour misconfiguration or wrong backup script called |

---

## Development Workflow

1. **Test changes** in manual terminal first: `python backup_scheduler.py`
2. **Verify logs** appear in `/z/git/rotina/log/`
3. **Commit changes** before restarting PC (Startup auto-runs old version on boot)
4. **Review platform detection** logic if adding OS-specific features
5. **Preserve append-only logging**—never break existing log files

---

## Code Style Notes

- **Python**: 3.x stdlib only; no virtual environment needed
- **Bash**: Use `set -o pipefail`; always quote variables
- **Paths**: Always normalize to Unix style in cross-platform code
- **Comments**: Document the "why" in scripts; guides (*.txt) explain "how"

