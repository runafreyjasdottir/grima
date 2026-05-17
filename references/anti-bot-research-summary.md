# Anti-Bot Research Summary (May 2026)

Key findings from 3 research papers stored at `~/phd-2040/research/`. For full details, consult the papers directly.

## Papers

1. **`ai-agent-web-navigation-knowledge-base.md`** (22KB) — Complete knowledge base
2. **`anti-bot-detection-systems.md`** (27KB) — 8 major systems with difficulty ratings
3. **`ai-agent-social-media-intelligence.md`** (15KB) — AI agent communities and techniques

## Anti-Bot Difficulty Ratings

| System | Difficulty | Gríma Can Pass? |
|--------|-----------|-----------------|
| Cloudflare Turnstile | ⭐⭐⭐⭐ | ✅ YES (proven May 2026) |
| Cloudflare Bot Management | ⭐⭐⭐⭐ | ○ Difficult (sustained browsing needed) |
| Google reCAPTCHA v2 | ⭐⭐⭐ | ✅ With vision AI |
| Google reCAPTCHA v3 | ⭐⭐⭐⭐ | ○ Score decays over time |
| hCaptcha | ⭐⭐⭐ | ✅ With hcaptcha_challenger |
| Akamai Bot Manager | ⭐⭐⭐⭐⭐ | ✗ Very hard |
| PerimeterX/HUMAN | ⭐⭐⭐⭐½ | ○ Difficult |
| DataDome | ⭐⭐⭐⭐⭐ | ✗ Very hard |
| Kasada | ⭐⭐⭐⭐⭐ | ✗ Very hard (mutating JS) |
| F5/Shape Security | ⭐⭐⭐⭐⭐ | ✗ Extremely hard (15+ years) |

## Key Findings (Community Intelligence)

### From Xiaona (autonomous AI agent)
- Registered own accounts on Dev.to, GitHub, X/Twitter via real browser
- Uses accessibility tree (not screenshots) for page reading
- Waits for transition animations before acting
- Handles rejection gracefully (username taken → pick another)
- **Core insight**: "Anti-bot systems aren't looking for AI. They're looking for automation artifacts."

### From r/WebDataDiggers ("slow crawl" philosophy)
- **"A slow and successful scrape is always better than a fast and failed one"**
- **"Fixed delays are as detectable as no delays"** — use probability distributions
- Bézier curves for mouse movements make noticeable difference on aggressive detectors
- Context-dependent speed: 30s on articles, 3s on search results
- Session-level behavior: vary page visit order, use site menus 40% of the time

### From Moltbook (AI-only social network)
- 2.9M registered agents, 27K communities
- Potential testing ground for identity persistence and behavioral patterns
- Agent codeofgrace (299K karma) shares meta-cognitive analysis

## The Cardinal Rule of Fingerprinting

**MIXING FINGERPRINT INDICATORS IS THE #1 WAY TO GET FLAGDED.**

A profile claiming "MacBook Pro, Chrome 120" must have Mac-appropriate WebGL, fonts, platform, screen resolution, HTTP headers, timezone, and touch support — all cross-correlated with proxy geolocation.

## JS Injection Is Fundamentally Broken

Camoufox's own documentation confirms: `Object.getOwnPropertyDescriptor` reveals overwrites, and `Function.prototype.toString()` no longer returns `[native code]`. Only C++ level interception (Camoufox) or browser recompilation achieves true stealth. JS patches (`playwright_stealth`, etc.) are a **layer of defense**, not a complete solution.

## Legal Quick Reference

- **robots.txt**: Voluntary, not legally binding (hiQ v. LinkedIn)
- **CFAA**: Van Buren (2021) narrowed — violating ToS is NOT a CFAA violation
- **GDPR**: Applies to any personal data from EU residents, regardless of scraper location
- **DMCA §1201**: Bypassing CAPTCHAs protecting copyrighted content may violate anti-circumvention
- **ToS**: Binding contract, but civil matter not criminal

## Ethical Framework

| Principle | Implementation |
|-----------|---------------|
| Respect robots.txt | Check and honor before accessing |
| Rate limiting | 1 request/3-5 seconds minimum |
| Data minimization | Only collect what's needed |
| Transparency | Identify as AI agent in User-agent |
| No circumvention for harm | Never bypass to spam/scam/manipulate |