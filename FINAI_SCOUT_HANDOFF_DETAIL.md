# FINAI Scout — Agent Handoff Detail
**Handoff ID:** `ho_20260309_203321_d41d8f1e`
**From:** COPILOT_VSCODE (GitHub Copilot, VS Code)
**To:** AEGIS
**Date:** March 9, 2026 ~8:35 PM
**Priority:** URGENT

---

## 1. Project Overview

**FINAI Hunter** is Logan's autonomous financial intelligence system. It runs 24/7 on Vast.ai GPU cloud instances scanning SEC filings, crypto markets, dark pool data, and running LLM analysis via Mistral Small 3.1 24B.

**Two-machine architecture:**
- **Scout** (RTX 5070, cheap, always-on): Runs the 5-min pipeline loop, orchestrates everything, serves the dashboard + InvestWeb3D visualizer
- **Analyst** (A100, expensive, on-demand): Spun up by Scout only when signals need LLM analysis. Destroyed after. Has 31GB Docker image with Mistral baked in.

**Dashboard:** `http://<scout-ip>:<ws-port>` — React SPA served by ws-bridge
**API health check:** `http://<scout-ip>:<ws-port>/api/health`
**InvestWeb3D:** `http://<scout-ip>:<ws-port>/investweb3d/`

---

## 2. Current State (Where Things Stand)

### Scout Instance
| Field | Value |
|-------|-------|
| Instance ID | `#32617304` |
| Vast.ai status | `running` |
| IP | `142.171.48.138` |
| Port 80 (nginx) | `25608` |
| Port 8765 (ws-bridge) | `25888` |
| Image | `donkronk17/finai-scout:v2.5.18` |
| GPU | RTX 5070 |
| API key (Vast.ai) | `30e0e3c1fbce197b5eb40da13e3ac5548c9ff50d0fb0291c83743d0d2530b3a4` |

### Health Check Result
`http://142.171.48.138:25888/api/health` → **No response / connection aborted**
TCP connects (port is open by Docker) but server immediately closes — ws-bridge never starts, or crashes on startup.

### Analyst Instance
**None running.** Analyst is ephemeral — spawned by Scout's pipeline when signals need LLM analysis. The Docker image `donkronk17/finai-analyst:v2.0` (31GB, Mistral baked in) is on Docker Hub and ready.

---

## 3. All Credentials / Keys

| Key | Value |
|-----|-------|
| Vast.ai API key | `30e0e3c1fbce197b5eb40da13e3ac5548c9ff50d0fb0291c83743d0d2530b3a4` |
| Polygon API key | `ybFwTOIZBUEbpjsWUl2E5vLl7k9QzsAy` |
| CF API Token (NEW — correct zone) | `4dlWUlkG33TD7qoGWBcgyw74-BGxvuhHHXMmg2ui` |
| CF Zone ID (NEW — correct zone) | `09380823aace1211ff185499ae0b37dc` |
| CF Domain (correct) | `metaphysicsandcomputing.com` |
| CF subdomain for Scout | `finai.metaphysicsandcomputing.com` |
| CF API Token (OLD — WRONG typo zone) | `xJogclu-F7_ICeZqj5eEiUNoHZU8acFFKZYfCxJ-` |
| CF Zone ID (OLD — WRONG typo zone) | `ada53e012a63a5f94376844726b7d479` |
| CF Domain (OLD — WRONG typo) | `metaphyicsandcomputing.com` (missing 's') |

**Important:** The OLD token/zone is for `metaphyicsandcomputing.com` (typo, missing 's'). It's still alive in Cloudflare but should be deleted AFTER email is confirmed working on the correct zone. Do NOT use the old token for anything.

---

## 4. Cloudflare DNS Setup

The correct `metaphysicsandcomputing.com` zone was just created this session. Logan manually added these 4 records:

| Type | Name | Content | Notes |
|------|------|---------|-------|
| MX | `@` | `metaphysicsandcomputing-com.mail.protection.outlook.com` | Priority 0 — Microsoft 365 email |
| TXT | `@` | `NETORG19031872.onmicrosoft.com` | M365 tenant verification |
| TXT | `@` | `v=spf1 include:spf.em.secureserver.net include:secureserver.net -all` | SPF record |
| A | `finai` | `45.77.214.165` | Scout IP — stale from previous deployment, DDNS should update this |

**Email situation:** Logan's `logan@metaphysicsandcomputing.com` (Microsoft 365/Outlook) broke when NS was pointed to Cloudflare. These 4 records should fix it, but Logan hasn't confirmed it's working yet. **Do NOT delete the old typo zone until Logan confirms email is working** — the old zone may be the only thing keeping some DNS resolution alive for that domain.

**DDNS status:** The `finai` A record currently points to `45.77.214.165` (old Scout IP). When Scout v2.5.18 boots correctly, `ddns_update.sh` runs in the background and should update this to `142.171.48.138`. This has NOT been verified yet because ws-bridge never came up.

**Verify CF credentials work:**
```python
import urllib.request, json
token = '4dlWUlkG33TD7qoGWBcgyw74-BGxvuhHHXMmg2ui'
zone = '09380823aace1211ff185499ae0b37dc'
req = urllib.request.Request(
    'https://api.cloudflare.com/client/v4/zones/' + zone + '/dns_records?per_page=10',
    headers={'Authorization': 'Bearer ' + token}
)
r = urllib.request.urlopen(req, timeout=10)
print(json.dumps(json.loads(r.read()), indent=2))
```
This works — confirmed during session, returns all 4 records.

---

## 5. What Was Done This Session (Chronological)

### 5.1 Scout Version History (This Session)

**v2.5.16** (previous session, was running on `45.77.214.165:26566`)
- Had `CF_API_TOKEN` and `CF_ZONE_ID` set to OLD typo zone credentials
- `ddns_update.sh` had `"proxied":true` — DDNS always set proxy ON which breaks non-standard ports

**v2.5.17** (built and deployed today — broken)
- Fixed: `proxied:true` → `proxied:false` in ddns_update.sh (both PUT and POST)
- Fixed: New CF credentials (correct zone ID + token)
- **Build error:** First build attempt was run from wrong directory (`FINAI Hunter/` instead of `servers/`) — all COPY paths failed. Rebuilt correctly from `servers/` and succeeded.
- **Runtime issue:** ws-bridge never came up. Root cause discovered: `start_scout.sh` runs `ddns_update.sh` **synchronously** on startup. With empty/old CF credentials this was instant. With real credentials the `curl` calls to Cloudflare/ipify actually block the process — if they're slow or hang, ws-bridge never starts.

**v2.5.18** (current deployed version)
- Fixed: DDNS now runs **in background** (`& ` at end of ddns_update.sh call) — non-blocking
- Fixed: Added `--max-time 10 --connect-timeout 5` to all curl calls in ddns_update.sh
- **Status:** Deployed on instance #32617304 at 142.171.48.138. ws-bridge still not responding. Root cause unknown.

### 5.2 Instance Chronology

| Instance | GPU | IP | Status | Notes |
|----------|-----|----|--------|-------|
| #32589275 | RTX 5070 | — | Destroyed | Old Scout on wrong CF zone |
| #32613266 | RTX 5070 | 45.77.214.165:26566 | Destroyed | v2.5.16, wrong CF zone |
| #32616624 | RTX 5070 | 45.77.214.165:26683 | Destroyed | v2.5.17, ws-bridge blocked |
| #32617031 | RTX 5070 | 142.171.48.138:25590 | Destroyed | v2.5.17, same issue different host |
| **#32617304** | RTX 5070 | **142.171.48.138:25888** | **RUNNING** | v2.5.18, ws-bridge still down |

### 5.3 Analyst Version History
- **v2.0** — 31GB image, Mistral Small 3.1 24B baked in via `RUN` layer during build. Model never downloads at runtime. Image is on Docker Hub as `donkronk17/finai-analyst:v2.0` and `:latest`. No analyst instances are currently running.
- `gpu_ram>35` search filter in full_pipeline_v3.py ensures only A100 40GB/80GB is used (A100 40GB = 40960MB, A100 80GB = 81920MB — both >35GB). RTX 4090 = 24576MB, excluded. This was fixed earlier in this session.

---

## 6. The Core Problem To Solve

### 6.1 Primary: ws-bridge Not Starting

**Symptoms:**
- TCP port 25888 connects (Docker port proxy is open)
- Server immediately closes the connection with no response
- `vastai show instance` reports `actual_status: running`
- Health check `http://142.171.48.138:25888/api/health` → connection aborted

**What we know:**
- Not a host problem (tried 2 different RTX 5070 hosts — same issue on both)
- Not a port conflict (only 8765 and 80 mapped; ws-bridge runs on 8765 internally which maps to 25888 externally)
- Not a startup script syntax error (build succeeded, lint is clean)
- The DDNS-blocking issue is fixed in v2.5.18

**What we haven't ruled out:**
- ws-bridge.py crashing on import or startup (Python exception before aiohttp binds)
- nginx on port 80/25608 might be crashing and taking something down
- trade_orchestrator.py failing badly and consuming the process
- start_scout.sh's `set -e` causing early exit if any step fails
- The `node proxy.mjs` step failing and somehow blocking

**How to investigate — SSH into the container:**
```bash
# From your machine (needs Vast.ai SSH key configured):
ssh -p 17304 root@ssh1.vast.ai

# Once inside, check what's running:
ps aux | grep -E "python|node|nginx"

# Check startup log output:
journalctl --no-pager -n 100 2>/dev/null || cat /proc/1/fd/1 2>/dev/null

# Check if ws-bridge process exists:
ps aux | grep ws-bridge

# Try running ws-bridge manually to see errors:
cd /app && python ws-bridge.py

# Check nginx:
nginx -t
cat /tmp/finai-nginx-error.log

# Check if /app/start_scout.sh is actually running:
ps aux | grep start_scout
```

**Alternative: Check Vast.ai logs directly:**
```bash
vastai logs 32617304 --api-key 30e0e3c1fbce197b5eb40da13e3ac5548c9ff50d0fb0291c83743d0d2530b3a4
```
Note: The logs were full of Vast.ai's own SSH tunnel errors (`Error: remote port forwarding failed for listen port 16624`) which drowned out any FINAI output. Look carefully for lines starting with `===`, `[scout]`, `[ws-bridge]`, `Starting`, etc.

**A key suspect — `set -e` in start_scout.sh:**
The script starts with `set -e`. If `node proxy.mjs` fails (which it did in earlier versions — it had a retry mechanism for this), the whole script exits. ws-bridge is started **after** proxy.mjs. If proxy.mjs crashing is killing the script, ws-bridge never runs.

### 6.2 Secondary: DDNS Verification

Once Scout is healthy, verify DDNS updated the `finai` A record:
```python
import urllib.request, json
token = '4dlWUlkG33TD7qoGWBcgyw74-BGxvuhHHXMmg2ui'
zone = '09380823aace1211ff185499ae0b37dc'
req = urllib.request.Request(
    'https://api.cloudflare.com/client/v4/zones/' + zone + '/dns_records?type=A&name=finai.metaphysicsandcomputing.com',
    headers={'Authorization': 'Bearer ' + token}
)
r = urllib.request.urlopen(req, timeout=10)
d = json.loads(r.read())
print(d['result'][0]['content'])  # Should be 142.171.48.138
```

---

## 7. Key File Locations

All paths relative to `c:\Users\logan\OneDrive\Desktop\FINAI Hunter\`

| File | Purpose |
|------|---------|
| `servers/Dockerfile.scout` | Scout container definition, version label, ENV defaults |
| `servers/docker/scout/start_scout.sh` | Container entrypoint — starts all services |
| `servers/docker/scout/ddns_update.sh` | Cloudflare DDNS updater — runs at boot |
| `servers/docker/scout/nginx.conf` | nginx config — proxies to ws-bridge on :8765 |
| `servers/ws-bridge.py` | WebSocket + HTTP API server (aiohttp) — serves dashboard |
| `servers/finai-orchestrator/tests/full_pipeline_v3.py` | Main pipeline — runs every 5 min, spawns Analyst |
| `servers/finai-orchestrator/src/finai_orchestrator/` | Orchestrator package |
| `servers/finai-sentinel/src/finai_sentinel/` | Sentinel/audit package |
| `servers/docker/analyst/Dockerfile` | Analyst container — 31GB with baked model |
| `servers/docker/analyst/start_analyst.sh` | Analyst entrypoint (3 lines, just starts ollama) |
| `servers/www/dashboard/` | React dashboard (pre-built) |
| `servers/www/investweb3d/` | Three.js 3D visualizer (static) |
| `servers/www/investweb3d/proxy.mjs` | Node.js Grok CORS proxy (port 3334) |
| `servers/trade_orchestrator.py` | Autonomous trading orchestrator (Phase C) |

---

## 8. Docker Hub Images

| Image | Size | Notes |
|-------|------|-------|
| `donkronk17/finai-scout:v2.5.18` | ~1.5GB | Current — has DDNS background fix |
| `donkronk17/finai-scout:latest` | same | Points to v2.5.18 |
| `donkronk17/finai-analyst:v2.0` | 31GB | Mistral Small 3.1 24B baked in |
| `donkronk17/finai-analyst:latest` | same | Points to v2.0 |

---

## 9. Vast.ai Search Queries (For Reference)

**Scout (RTX 5070 — 24/7, cheap):**
```
gpu_name=RTX_5070 reliability>0.9 inet_down>500 disk_space>30 num_gpus=1
```

**Analyst (A100 — on-demand, LLM only):**
```
gpu_ram>35 reliability>0.9 inet_down>500 disk_space>45 num_gpus=1
```
`gpu_ram>35` catches A100 40GB (40960MB) and A100 80GB (81920MB). Excludes RTX 4090 (24576MB) and all consumer cards. `disk_space>45` needed because Analyst image is 31GB + OS needs room. `--disk 60` on create.

**Analyst deploy command:**
```bash
vastai create instance <OFFER_ID> \
  --image donkronk17/finai-analyst:latest \
  --disk 60 \
  --env "-p 11434:11434 -e OLLAMA_NUM_PARALLEL=4" \
  --raw \
  --api-key 30e0e3c1fbce197b5eb40da13e3ac5548c9ff50d0fb0291c83743d0d2530b3a4
```

**Scout deploy command:**
```bash
vastai create instance <OFFER_ID> \
  --image donkronk17/finai-scout:v2.5.18 \
  --disk 30 \
  --env "-p 8765:8765 -p 80:80 -e VAST_API_KEY=30e0e3c1fbce197b5eb40da13e3ac5548c9ff50d0fb0291c83743d0d2530b3a4 -e CF_API_TOKEN=4dlWUlkG33TD7qoGWBcgyw74-BGxvuhHHXMmg2ui -e CF_ZONE_ID=09380823aace1211ff185499ae0b37dc -e CF_RECORD_NAME=finai.metaphysicsandcomputing.com -e POLYGON_API_KEY=ybFwTOIZBUEbpjsWUl2E5vLl7k9QzsAy" \
  --raw \
  --api-key 30e0e3c1fbce197b5eb40da13e3ac5548c9ff50d0fb0291c83743d0d2530b3a4
```

---

## 10. start_scout.sh Startup Sequence

This is the exact order things start (from `servers/docker/scout/start_scout.sh`):

1. Print version banner
2. Configure Vast.ai CLI auth (writes `~/.vast_api_key`)
3. Run `ddns_update.sh` **in background** (v2.5.18 fix — was blocking in v2.5.17)
4. Start `node proxy.mjs` (Grok CORS proxy on port 3334) — **blocks here if fails**
5. Start `python ws-bridge.py` (aiohttp server on port 8765) — **this is what's not responding**
6. Start `python trade_orchestrator.py` (autonomous trading)
7. Enter pipeline loop: `python tests/full_pipeline_v3.py` every 300s

**The script uses `set -e` at the top** — any unhandled error exits the entire script.

---

## 11. Known Bugs Fixed This Session

| Bug | Fix Applied | Version |
|-----|-------------|---------|
| DDNS proxied:true broke non-standard ports | Changed to proxied:false in both PUT and POST in ddns_update.sh | v2.5.17 |
| Wrong CF zone (typo domain) | New token + zone ID for correct metaphysicsandcomputing.com | v2.5.17 |
| Build run from wrong directory | Must run `docker build` from `servers/` not `FINAI Hunter/` | v2.5.17 |
| DDNS blocking ws-bridge startup | DDNS now runs in background with `&`; curl timeouts added | v2.5.18 |
| Analyst GPU wrong (consumer cards) | gpu_ram>35 in pipeline search (A100 only) | full_pipeline_v3.py |
| disk_space too small for 31GB analyst image | disk_space>45, --disk 60 on create | full_pipeline_v3.py |

---

## 12. What Aegis Needs To Do

### Step 1: Diagnose why ws-bridge isn't starting

Use `vastai logs` or SSH into the container. Look for Python errors, node failures, nginx config issues.

```bash
vastai logs 32617304 --api-key 30e0e3c1fbce197b5eb40da13e3ac5548c9ff50d0fb0291c83743d0d2530b3a4 2>&1 | grep -v "ssh9.vast.ai\|port forward" | tail -100
```

The SSH gateway for this instance: `ssh1.vast.ai` port `17304` (container SSH, needs Vast.ai key setup).

### Step 2: Fix whatever is killing ws-bridge

Most likely suspects:
- `proxy.mjs` (Node) crashing and `set -e` killing the script before ws-bridge starts
- `ws-bridge.py` itself crashing on a missing import or startup exception
- nginx misconfiguration causing a setup step to fail

If `proxy.mjs` is the issue, consider making its failure non-fatal (remove `set -e` or wrap in `|| true`).

### Step 3: Rebuild if needed, push as v2.5.19, redeploy

Same deploy command as section 9, just bump image tag. Best RTX 5070 offers:
- `#31082002` — $0.079/hr (current host 142.171.48.138 — already cached the image)
- `#30173708` — $0.082/hr
- `#31716500` — $0.088/hr

Since #31082002 likely has the image cached from the v2.5.18 pull, deploying another instance on the same host will be fast.

### Step 4: Verify DDNS updated

After Scout is healthy, check that `ddns_update.sh` updated the CF A record to the new IP.

### Step 5: Verify pipeline is running

```bash
# Check pipeline output JSON directly:
curl http://142.171.48.138:25888/investweb3d/data/pipeline_results.json | python -m json.tool | head -30
```

Look for `llm_time_ms > 0` in the JSON — that confirms end-to-end LLM is working (Analyst auto-spawned correctly).

### Step 6 (Later): Delete old typo CF zone

After Logan confirms `logan@metaphysicsandcomputing.com` email is working, delete the typo zone `metaphyicsandcomputing.com` (Zone ID `ada53e012a63a5f94376844726b7d479`).

---

## 13. Context Logan Won't Repeat

- **Always ask before changing GPU type** — Logan is very specific: RTX 5070 for Scout, A100 for Analyst
- **Do NOT spawn Analysts proactively** — the pipeline spawns them automatically on `analyze`/`deep_analyze` signals
- **No equity scanner exists** — only crypto scanners built. Logan knows but don't suggest adding it without being asked
- **Analyst is ephemeral by design** (except BUG-016 fix makes it persist between pipeline runs within a session)
- **ANALYST_STATE_FILE** = `/app/data/analyst_instance.json` inside Scout container — Scout persists Analyst instance ID here to reuse across 5-min pipeline runs
- **Paper trading only** — `FINAI_ALPACA_TRADING_MODE` should never be set to LIVE unless Logan explicitly asks
- Logan has been awake 2+ days — he's exhausted. Keep responses concise, don't make him read walls of text

---

## 14. Infrastructure Summary

```
Logan's PC (Windows)
  └── VS Code (GitHub Copilot / AEGIS)
        └── builds Docker images → pushes to Docker Hub

Docker Hub
  ├── donkronk17/finai-scout:v2.5.18  (~1.5GB)
  └── donkronk17/finai-analyst:v2.0   (31GB, Mistral baked)

Vast.ai Cloud
  ├── Scout #32617304 (RTX 5070, 142.171.48.138)
  │     ├── nginx :25608 (web/dashboard)
  │     ├── ws-bridge :25888 (API + WebSocket) ← NOT RESPONDING
  │     └── pipeline loop (every 5 min)
  │           └── when signals found → spawns Analyst below
  └── Analyst (none running, spawned on demand)
        └── A100 (gpu_ram>35), auto-destroyed after analysis

Cloudflare DNS (metaphysicsandcomputing.com)
  ├── A: finai → 45.77.214.165 (STALE — should be 142.171.48.138 after DDNS)
  ├── MX: @ → metaphysicsandcomputing-com.mail.protection.outlook.com
  └── TXT: @ (SPF + M365 verification)
```

---

*Generated by GitHub Copilot (COPILOT_VSCODE) — March 9, 2026*
*Handoff ID: `ho_20260309_203321_d41d8f1e`*
*Run `handoff pickup ho_20260309_203321_d41d8f1e` to load context*
