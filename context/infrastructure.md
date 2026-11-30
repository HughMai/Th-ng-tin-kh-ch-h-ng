# Infrastructure & Deployment Guide

This document is the authoritative engineering reference for the **Hostinger VPS ("Hermes")** and associated deployment architecture.
Future AI agents: consult this guide before running SSH commands, deploying containers, editing Caddyfile configurations, or modifying backup scripts.

---

## 1. VPS Overview & Connection Details

- **Host / IP:** `187.77.133.39`
- **Hostname:** `Hermes`
- **Provider:** Hostinger KVM VPS (Ubuntu 24.04 LTS)
- **User:** `root`
- **Authentication:** Passwordless Ed25519 SSH Key (`~/.ssh/vps_key`, configured in `~/.ssh/config`)
- **Connection Aliases:**
  ```bash
  ssh hermes
  # or
  ssh root@187.77.133.39
  ```
- **Fallback Credentials:** If SSH key is unavailable, root password lives in `agents/hermes/.env` (`VPS_root_password`). Never commit plain passwords to git.

---

## 2. Server Resource & Stability Setup

- **RAM & CPU:** 4GB RAM, 2 vCPUs.
- **Swap Safety Net:** 4GB persistent swapfile (`/swapfile`) configured with `vm.swappiness=20`.
  - Prevents Linux OOM (Out-Of-Memory) killer from terminating database processes during Docker image builds or traffic spikes.
  - Verify via `ssh hermes "free -h"`.

---

## 3. Docker Containers & Network Topology

All user-facing services connect to an external Docker bridge network: `caddy_shared`.

```mermaid
flowchart TD
    Client["HTTPS Traffic (Port 80/443)"] --> Caddy["caddy<br>(/opt/caddy)"]
    
    subgraph caddy_shared Network
        Caddy -->|crm.hungthanhphat.vn:8000| CRM["htp-crm-app<br>(FastAPI - /opt/htp-crm)"]
        Caddy -->|thuchi.hungthanhphat.vn:8000| ThuChi["thuchi-app<br>(FastAPI - /opt/htp-thuchi)"]
        Caddy -->|ads.187-77-133-39.sslip.io:8080| Ads["ads-intake<br>(/opt/ads-review)"]
        Caddy -->|reader.187-77-133-39.sslip.io:8000| Reader["reader-app<br>(/opt/reader)"]
        
        CRM <-->|Internal API :8100| Bot["htp-crm-bot<br>(zca-js, groups: Hughie's own Zalo)"]
        CRM -->|catalog + Gửi Zalo DMs :8100| BotDM["htp-crm-bot-dm<br>(zca-js, strangers: burner SIM)"]
        CRM <-->|X-Thuchi-Token :8000| ThuChi
    end
    
    subgraph Standalone / Host
        Hermes["hermes-agent-1<br>(Telegram @BaoBei09bot)"]
        BackupCron["Cron 02:00<br>(/opt/backup-local.sh)"] --> TelegramDispatcher["/opt/send-telegram-backup.sh"]
        TelegramDispatcher -->|Off-Box Push| TelegramAPI["Telegram Documents API"]
    end
```

### Active Containers Matrix
| Container Name | Internal Port | Host / URL | Purpose |
|---|---|---|---|
| `caddy` | 80, 443 | `0.0.0.0:80, 443` | Standalone Caddy 2 reverse proxy with automatic ZeroSSL / Let's Encrypt TLS certificates. |
| `htp-crm-app` | 8000 | `crm.hungthanhphat.vn`<br>`crm.187-77-133-39.sslip.io` | HTP Door CRM, Báo Giá engine, PWA backend. |
| `htp-crm-bot` | 8100 | Internal network | Zalo group bot (Node.js + `zca-js`, `BOT_ROLE=group`) on Hughie's own Zalo since 30/11. Sends morning digests and group pings, answers `viec` / `xong` / `nhac`. Session in `/opt/htp-crm/data-bot-group/`. |
| `htp-crm-bot-dm` | 8100 | Internal network | Same image, `BOT_ROLE=dm`, on the burner SIM: the only account that messages strangers (website catalog PDFs, Gửi Zalo). Session + catalogs in `/opt/htp-crm/data-bot/`. |
| `thuchi-app` | 8000 | `thuchi.hungthanhphat.vn`<br>`thuchi.187-77-133-39.sslip.io` | Sổ Thu Chi daily cash flow book with independent accountant auth. |
| `ads-intake` | 8080 | `ads.187-77-133-39.sslip.io` | Google Ads review payload receiver. |
| `reader-app` | 8000 | `reader.187-77-133-39.sslip.io` | Personal read-aloud server. |
| `hermes-agent-5c1k-hermes-agent-1` | 4860 | Local only | Nous Research Hermes Agent assistant on Telegram (`@BaoBei09bot`). |

---

## 4. Deployment Runbooks

> **CRITICAL RULE:** Deployment folders on the VPS (`/opt/htp-crm`, `/opt/htp-thuchi`, `/opt/caddy`) are **scp directories**, NOT git repositories. Running `git pull` on the VPS does nothing. Always deploy by copying changed application files via `scp` and rebuilding the container.

### 4.1 Deploying HTP CRM (`product/htp-crm`)
1. Run local tests:
   ```powershell
   python -m pytest product/htp-crm/tests_*.py
   ```
2. Backup production database before deploy:
   ```bash
   ssh hermes "/opt/backup-local.sh"
   ```
3. Copy updated code files:
   ```powershell
   scp product/htp-crm/app.py product/htp-crm/store.py product/htp-crm/views.py product/htp-crm/pricing.py product/htp-crm/baogia.py product/htp-crm/hopdong.py hermes:/opt/htp-crm/
   ```
4. If frontend assets or bot code changed:
   ```powershell
   scp -r product/htp-crm/static hermes:/opt/htp-crm/
   scp product/htp-crm/zalo-bot/bot.js hermes:/opt/htp-crm/zalo-bot/
   ```
5. Rebuild and restart container:
   ```bash
   ssh hermes "cd /opt/htp-crm && docker compose up -d --build"
   ```
6. Verify live health:
   ```bash
   ssh hermes "docker ps | grep htp-crm"
   curl -I https://crm.hungthanhphat.vn
   ```

### 4.2 Deploying Sổ Thu Chi (`product/htp-thuchi`)
1. Copy code files:
   ```powershell
   scp product/htp-thuchi/app.py product/htp-thuchi/store.py product/htp-thuchi/views.py hermes:/opt/htp-thuchi/
   ```
2. Rebuild container:
   ```bash
   ssh hermes "cd /opt/htp-thuchi && docker compose up -d --build"
   ```
3. Verify:
   ```bash
   curl -I https://thuchi.187-77-133-39.sslip.io
   ```

### 4.3 Reloading Caddy Reverse Proxy
When modifying `/opt/caddy/Caddyfile`:
```bash
ssh hermes "docker exec caddy caddy reload --config /etc/caddy/Caddyfile"
```
Zero downtime — existing TLS certificates and active HTTP connections are preserved.

---

## 5. Backup & Disaster Recovery Architecture

```
Daily 02:00 Cron (/opt/backup-local.sh)
    │
    ├──> VACUUM INTO /opt/backups/htp-YYYYMMDD.db.gz (Local 30-day retention)
    ├──> VACUUM INTO /opt/backups/thuchi-YYYYMMDD.db.gz
    │
    └──> Calls /opt/send-telegram-backup.sh
              │
              └──> Dispatches .db.gz directly to Hughie's Telegram (@BaoBei09bot)
```

1. **Local Safe Snapshots:**
   - Script `/opt/backup-local.sh` runs daily at 02:00 UTC via `/etc/cron.d/htp-backup`.
   - Uses SQLite `VACUUM INTO` command ensuring database consistency even during live WAL writes.
   - Compresses into `.gz` and enforces 30-day rolling retention in `/opt/backups/`.
2. **Automated Off-Box Telegram Delivery:**
   - Script `/opt/send-telegram-backup.sh` is triggered immediately following the local snapshot.
   - Pushes both `htp.db.gz` and `thuchi.db.gz` directly as documents to Hughie's private Telegram chat (`chat_id: 8720641622`).
   - Telegram API status logged to `/var/log/htp-backup.log`.
3. **Local Cold Storage Pull Routine:**
   - Local script `scripts/pull-backups.ps1` downloads all snapshots from `/opt/backups/` into `C:\Users\mth97\HTP_Backups/`.
   - Run anytime via:
     ```powershell
     powershell -ExecutionPolicy Bypass -File .\scripts\pull-backups.ps1
     ```
4. **Restoring from Backup:**
   To restore a database snapshot on the VPS:
   ```bash
   # Stop container
   cd /opt/htp-crm && docker compose stop app
   # Uncompress snapshot to data directory
   gunzip -c /opt/backups/htp-crm-YYYYMMDD.db.gz > /opt/htp-crm/data/htp.db
   # Verify SQLite integrity
   sqlite3 /opt/htp-crm/data/htp.db "PRAGMA integrity_check;"
   # Restart container
   docker compose up -d app
   ```
