# Detection Methods Catalog — Vörðr (Guardian-Watcher)

Known bot detection techniques and their Gríma countermeasures.

---

## 1. Keystroke Dynamics Analysis

**What it detects**: Timing patterns between keydown/keyup events. Bots have nearly uniform timing; humans have log-normal distributed delay patterns.

**Detection signals**:
- Inter-key delay variance too low (bots: σ ≈ 0; humans: log-normal σ ≈ 0.3-0.5)
- Key hold duration too consistent (bots: constant; humans: varies 40-150ms)
- No proofreading pauses between fields
- Instant transition from last field to submit button

**Gríma countermeasures**:
- `lognormal_keystroke()` — Log-normal distributed inter-key delays
- `inject_typos()` — 3-5% typo rate with backspace correction
- `proofreading_pause()` — Variable pauses after each field
- `pre_submit_review()` — 3-15 second pause before submit

**Detection confidence**: HIGH — This is one of the most reliable detection methods.

## 2. Mouse Movement Trajectory Analysis

**What it detects**: Path shape, velocity profile, acceleration patterns. Bots move in straight lines with constant speed; humans use curved, jerky paths.

**Detection signals**:
- Movement curvature too low (straight line = bot)
- Velocity too constant (no acceleration/deceleration = bot)
- No micro-movements or jitter (pixel-perfect = bot)
- No overshoot behavior (dead-on target = bot)
- Clicks at exact center of buttons (humans click off-center)

**Gríma countermeasures**:
- `generate_bezier_path()` — Cubic Bézier curves with random control points
- `generate_click_sequence()` — Move → hover → offset-click sequence
- Overshoot + correction on 70% of click targets
- Jitter: ±1.5-2.5px random vertical displacement
- Hover before click: 300-800ms

**Detection confidence**: HIGH — Modern detection scores mouse movement on a 0-1 scale.

## 3. Canvas Fingerprinting

**What it detects**: Unique rendering differences between browser environments. Headless browsers produce distinct canvas hashes.

**Detection signals**:
- Canvas hash matches known headless/automated browser signatures
- WebGL renderer reports "SwiftShader" (headless Chrome)
- Canvas fingerprint identical across sessions (no variation = bot)
- Unexpected color/glyph rendering

**Gríma countermeasures**:
- `grima_patchStealth()` — Adds ±1 pixel noise to canvas rendering
- `generate_webgl_noise()` — Realistic WebGL vendor/renderer pairs
- Camofox — Firefox-based anti-fingerprinting browser (preferred)
- Use consistent fingerprints across sessions (not random per session)

**Detection confidence**: VERY HIGH — Canvas fingerprinting is extremely difficult to bypass.

## 4. Behavioral Biometrics

**What it detects**: Overall behavioral patterns during a session — how the user reads, scrolls, clicks, and navigates.

**Detection signals**:
- Zero idle time between actions
- No mouse movement between page load and first action
- Instant form submission after filling (no review time)
- No scroll activity on long pages
- Perfect sequential field navigation (field 1 → 2 → 3 → 4 with no backtracking)
- No "reading" behavior before interaction

**Gríma countermeasures**:
- `grima_ambientNoise()` — Periodic micro-movements, scrolls, hovers during idle
- `page_load_pause()` — 1.5-12 second pauses after page loads
- `scroll_reading_pause()` — Scroll-through behavior on long pages
- 25% chance of backtracking to "re-check" a field (no changes)
- Pre-submission review pauses (Hugsa principle)

**Detection confidence**: HIGH — A full session replay reveals bot vs human in seconds.

## 5. navigator.webdriver Detection

**What it detects**: The `navigator.webdriver` property is `true` in all automated browsers.

**Detection signals**:
- `navigator.webdriver === true` (Playwright, Puppeteer, Selenium)
- `navigator.webdriver === undefined` (patched — some detection scripts check for this)
- Missing `navigator.plugins` (headless browsers have none)
- Unusual `navigator.languages` array

**Gríma countermeasures**:
- `grima_patchStealth()` — Overrides `navigator.webdriver` to undefined
- `generate_navigator_overrides()` — Realistic plugins, languages, hardware concurrency
- Camofox — Already handles navigator patching

**Detection confidence**: MEDIUM — Easily patched but some sites check early.

## 6. Event Timing Consistency

**What it detects**: Perfect timing between page load, DOM content loaded, first paint, and first interaction. Bots interact instantly after load; humans have variable delays.

**Detection signals**:
- `loadEventEnd` → `firstInputDelay` < 100ms (too fast)
- No interaction events between load and first meaningful action
- `performance.timing` shows unrealistic patterns
- Scroll events start at exact page top (no idle scroll)

**Gríma countermeasures**:
- `page_load_pause()` — Delay first interaction 1.5-12 seconds
- `grima_ambientNoise()` — Fire micro-events during idle periods
- Random variation in all timing (never constant delays)

**Detection confidence**: MEDIUM — Requires `performance.timing` access, which some sites block.

## 7. Device Fingerprinting

**What it detects**: Network and device characteristics that create a persistent fingerprint.

**Detection signals**:
- IP address reputation (datacenter IPs flagged)
- TLS fingerprint (JA3/JA4) matching known automation libraries
- HTTP/2 fingerprint (SETTINGS frame, PRIORITY frames)
- DNS resolution timing patterns
- Screen resolution + vendor combination matching known bots

**Gríma countermeasures**:
- Residential proxy — Masks datacenter IP
- Camofox — Firefox-based, reduces TLS fingerprint anomaly
- `generate_viewport_offset()` — Realistic screen resolution combinations
- `generate_navigator_overrides()` — Consistent device parameters

**Detection confidence**: VERY HIGH for IP reputation. HIGH for TLS.

## 8. Session & Cookie Analysis

**What it detects**: Patterns in cookies, session tokens, and browsing history.

**Detection signals**:
- New session with no prior cookies (first-time fingerprint)
- Cookies set too quickly after page load (bot speed)
- No history of browsing other pages on the same site
- Session token reuse patterns indicating automation

**Gríma countermeasures**:
- Warm up sessions: visit unrelated pages first, then navigate to target
- Accept and store all cookies naturally
- Add realistic referrer headers
- Use consistent session fingerprints (don't randomize per request)

**Detection confidence**: MEDIUM — Depends on implementation sophistication.

## 9. Client Hints

**What it detects**: `Sec-CH-UA` headers sent by browsers revealing exact browser version, platform, and architecture.

**Detection signals**:
- `Sec-CH-UA` shows automated browser or mismatched version
- Missing client hints that a real browser would send
- User-Agent doesn't match client hints

**Gríma countermeasures**:
- Camofox — Handles client hints correctly
- If using CDP: set proper client hint headers matching the user-agent
- Never mix Chrome user-agent with Firefox client hints

**Detection confidence**: MEDIUM — Not all sites check client hints.

## 10. reCAPTCHA / hCaptcha Score

**What it detects**: Invisible reCAPTCHA v3 assigns a 0-1 risk score to every interaction. hCaptcha does similar.

**Detection signals**:
- Risk score below 0.7 (bots typically score 0.1-0.3)
- Score based on mouse movement quality, timing, and browser fingerprint
- No interaction history with Google/hCaptcha (new fingerprint)

**Gríma countermeasures**:
- All behavioral primitives (timing, movement, pauses)
- `grima_ambientNoise()` — Keep interaction signals active
- Use Camofox for browser fingerprint layer
- Build up interaction history over time (warm up sessions)
- Consider using reCAPTCHA solving services for high-stakes scenarios

**Detection confidence**: VARIES — Some implementations are strict, others are lenient.

---

## Detection Defense Priority

When applying Gríma countermeasures, prioritize in this order:

1. **Stealth patches** — `grima_patchStealth()` (removes navigator.webdriver, etc.)
2. **Browser fingerprint** — Use Camofox or apply `fingerprint_noise.py` overrides
3. **Keystroke dynamics** — `lognormal_keystroke()` + `inject_typos()` + `proofreading_pause()`
4. **Mouse movement** — `generate_bezier_path()` + `generate_click_sequence()`
5. **Behavioral noise** — `grima_ambientNoise()` + `page_load_pause()` + `scroll_reading_pause()`
6. **Session warmup** — Browse unrelated pages before target interaction
7. **IP reputation** — Residential proxy if available

Steps 1-5 are handled by Gríma. Step 6 is a recommended interaction pattern. Step 7 requires external infrastructure.