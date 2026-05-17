# Python Package Security Audit (May 2026)

## Methodology

Before installing ANY Python package for browser automation or web navigation:
1. Check PyPI for known CVEs (use `pip audit` or manual search)
2. Check license compatibility (GPL = copyleft, NOASSERTION = risk)
3. Check maintainer count, issue count, last update date
4. Check for `exec()`/`eval()` in source code (code injection risk)
5. Check dependency tree for conflicts with existing packages
6. Install with `--break-system-packages` on Pi (user-site install to `~/.local`)

## Safe — Installed

| Package | Version | License | Status |
|---------|---------|---------|--------|
| scrapling | 0.4.7 | BSD-3 | ✅ Safe — 3-tier scraping, Cloudflare bypass |
| curl_cffi | 0.15.0 | MIT | ✅ Safe — TLS fingerprint impersonation, CVE fixed |
| patchright | 1.59.1 | Apache-2.0 | ✅ Safe — Playwright fork, CDP leak fixes |
| fake-useragent | 2.2.0 | MIT (archived) | ✅ Safe — will go stale, rotate periodically |

## Already Installed (from previous sessions)

| Package | Version | Purpose |
|---------|---------|---------|
| camoufox | 0.4.11 | Anti-fingerprint Firefox |
| playwright_stealth | 2.0.3 | Playwright stealth patches |
| nodriver | 0.48.1 | Undetected Chrome CDP |
| hcaptcha_challenger | 0.19.0 | AI CAPTCHA solver |
| playwright | 1.59.0 | Browser automation engine |

## Rejected — With Reasons

| Package | Reason | Severity |
|---------|--------|----------|
| botright | Broken `hcaptcha_challenger.agents.AgentT` dependency (doesn't exist in v0.19.0). GPL-3.0 copyleft. Single maintainer. Downgraded playwright 1.59.0→1.40.0 via `undetected-playwright-patch`. | 🔴 UNSAFE |
| ghost-cursor | No Python package exists. 3-year stale Node.js port. | 🔴 N/A |
| DrissionPage | `exec()`/`eval()` code injection risk. NOASSERTION license. 264 open issues. | ⚠️ CAUTION |
| flaresolverr | Binds 0.0.0.0. RC version. Yanked dependencies. waitress CVEs. | ⚠️ Docker only |

## Critical Dependency Conflict

**botright → undetected-playwright-patch → playwright 1.40.0**

This downgrades playwright from 1.59.0 to 1.40.0, which BREAKS Camoufox and all existing tests. If botright must be installed in the future, force-reinstall playwright afterward:

```bash
pip install --break-system-packages --force-reinstall playwright==1.59.0
```

## Key Insight: No Single Tool Covers the Stack

Our Gríma + Camoufox + playwright_stealth combination is already one of the most comprehensive anti-detection setups available. The main gaps:
- **FlareSolverr** (Cloudflare challenges that behavior can't solve) — Docker only
- **Rebrowser patches / Patchright** (Playwright CDP leak fixes) — ✅ Now installed

## Research Papers

Full catalog of 50+ tools in `~/phd-2040/research/web-navigation-intelligence-catalog.md`