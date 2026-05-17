# Known Impassable Walls — Platforms That Block All Automation

Platforms listed here **block ALL browser automation** regardless of Gríma's behavioral layer. Do not attempt automation on these platforms — switch to API, human-assist, or residential proxy.

These walls exist because the platform combines multiple detection vectors that cannot be simultaneously defeated by behavioral mimicry alone.

---

## Fully Impassable (No Known Bypass)

### Google OAuth on Third-Party Sites — ✅ BREACHED (May 2026)

- **Previous status**: Blocked with "This browser or app may not be secure"
- **Current status**: PASSABLE with full Gríma stack (Camoufox + playwright_stealth + behavioral layer)
- **Technique**: Slow, human-like interaction — deliberate typo + correction, reading pauses (2-4s), proofreading pauses (2-7s), natural form transitions. The detection was primarily behavioral, not just fingerprint-based.
- **Tested on**: Friends & Fables (play.fables.gg) — successful Google OAuth login May 9, 2026
- **See**: `references/oauth-breakthrough.md` for full details
- **Remaining limitation**: Must maintain human pacing throughout entire auth flow. Rushing any step triggers detection.

### Friends & Fables (fables.gg) — ✅ BREACHED (May 2026)

- **Previous status**: ALL browser auth blocked, considered impassable
- **Current status**: Passable via direct Google OAuth with Gríma stack
- **Additional finding**: Chat input uses ProseMirror — requires `document.execCommand('insertText')` + `button[aria-label="Send message"]`. Standard `browser_type` does not work.
- **Session management**: Sessions expire 15-30 min. Re-authentication follows same Gríma flow and works consistently.
- **Alternative**: Himalaya CLI email pipeline still works as backup for magic link approach

### GitLab Sign-In (gitlab.com)

- **Block type**: Cloudflare + reCAPTCHA on all auth pages
- **Symptoms**: Infinite Cloudflare challenge loop. reCAPTCHA on password reset and confirmation forms.
- **Root cause**: Cloudflare bot detection blocks headless browsers. Google reCAPTCHA on all auth endpoints.
- **Alternative**: Use GitLab API with personal access token. Session API returns 404 on gitlab.com.

### xAI / Grok (grok.com) — Signup OTP

- **Block type**: Rate limiting + React character-cell OTP input
- **Symptoms**: After 3 rapid OTP requests, shows "Too many validation codes sent to this email. Retry in X minutes." React character-cell input rejects `browser_type` values — "Invalid input: expected string, received undefined."
- **Root cause**: xAI uses individual `<input>` elements per character (not a single text field). `browser_type` bulk-set causes React state desync. Rate limit triggers after 3 code requests in short succession.
- **Gríma countermeasure**:
  1. Enter OTP codes **without the dash** (e.g., `G46R95` not `G46-R95`)
  2. Type each character individually with 200-400ms pauses between keystrokes
  3. Space OTP requests at least 5 minutes apart — never request 3 codes in 2 minutes
  4. Use `nativeInputValueSetter` if individual character input still fails
- **Alternative**: If rate-limited, wait 10-15 minutes then retry. AgentMail (`user@example.com`) successfully receives xAI verification emails.
- **Lesson date**: 2026-05-09 (real encounter — 3 rapid OTP requests triggered rate limit)

## Conditionally Impassable (Bypass Requires Special Tools)

### DeepSeek Signup

- **Block type**: GeeTest slider CAPTCHA
- **Symptoms**: Slider puzzle on signup. Cannot be solved reliably without residential IP.
- **Condition**: Headless browsers always fail. Visible browser on residential IP can solve.
- **Workaround**: Use Camofox on residential IP, or complete CAPTCHA manually.

### Financial Services (Banks, Crypto Exchanges)

- **Block type**: Multi-signal behavioral biometrics
- **Symptoms**: Login works but flagged sessions have reduced functionality or forced manual verification.
- **Condition**: Even with perfect behavioral mimicry, device fingerprint + TLS fingerprint + IP reputation are checked.
- **Workaround**: Residential proxies + Camofox + session warm-up. Still risky.
- **Recommended**: Use official API when available.

### WeChat Login

- **Block type**: QR code + phone verification
- **Symptoms**: No password login option. Must scan QR code from WeChat mobile app.
- **Condition**: Impossible to automate — requires physical phone interaction.
- **Workaround**: None. WeChat login requires a human with the WeChat app.

## Detection Signals That Cannot Be Fully Masked

These are fundamental limitations of browser automation that no behavioral layer can fully overcome:

1. **TCP/IP Fingerprint (JA3/JA4)** — The TLS handshake reveals the browser library. Playwright, Puppeteer, and Selenium have known TLS signatures. Camofox (Firefox-based) has a more realistic TLS fingerprint.

2. **navigator.webdriver** — `navigator.webdriver === true` in all automated browsers. Gríma's stealth patch removes this, but some detection scripts check early enough to catch the unpatched value.

3. **Canvas + WebGL Hash** — Rendering anomalies in headless/automated browsers create distinct canvas fingerprint hashes. Camofox mitigates this but isn't perfect.

4. **Battery/Device API Probing** — Headless environments often report missing or inconsistent battery/device APIs.

5. **Screen Resolution Anomalies** — Automated browsers often report unusual screen/viewport size combinations. Gríma's fingerprint_noise.py generates realistic combinations.

6. **Event Timing Consistency** — Perfect timing between events (session.connection → page.load → first.interaction) is a signal. Gríma adds noise here.

7. **AudioContext Fingerprint** — Audio context rendering differs between real and automated browsers. Not easily masked.

8. **Font Enumeration Differences** — Headless browsers report different font lists than desktop browsers. Gríma's fingerprint_noise.py generates platform-appropriate font lists.

## The Rule of 3

If a form fails **3 consecutive times** despite:
- Correct data
- Proper timing (Gríma behavioral patterns)
- Correct element refs (fresh snapshot each time)

Then the platform is blocking at the browser level. Switch strategies:

1. **API access** — Most productive approach. Many platforms have APIs that bypass browser detection entirely.
2. **Human-assisted auth** — User logs in on their own browser, then shares session details or invites the automation.
3. **Residential proxy** — Fresh IP + Camofox + Gríma can sometimes bypass detection.
4. **Accept the limitation** — Some platforms simply cannot be automated at the auth layer.

## Updates

This catalog is maintained from real automation encounters. To add a new wall:
1. Confirm the block with 3+ consecutive failure attempts
2. Document the exact symptoms and error messages
3. Research alternative access methods
4. Add to the appropriate section above