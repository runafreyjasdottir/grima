---
name: grima
description: Use when browser automation needs human-like behavior. Injects realistic timing, typos, cursor paths, and pauses into any browser interaction to evade bot detection.
version: 2.0.0
author: Rúnhild Svartdóttir, Mythic Engineering
license: MIT
metadata:
  hermes:
    tags: [browser, automation, stealth, bot-detection, human-mimicry, timing, anti-detection]
    related_skills: [browser-automation, captcha-ninja, camofox-browser, anti-bot-navigation, human-web-patterns, web-session-management]
arsenal_note: "camoufox 0.4.11, playwright_stealth 2.0.3, nodriver 0.48.1, hcaptcha_challenger 0.19.0, playwright 1.59.0, scrapling 0.4.7, curl_cffi 0.15.0, fake-useragent 2.2.0, patchright 1.59.1. NOT installed: botright(broken deps/GPL), flaresolverr(Docker only), DrissionPage(exec/eval), ghost-cursor(no Python pkg)"
---

# Gríma — The Mask That Breathes

Behavioral layer for human-mimicry in browser automation. Named for the Old Norse word for "mask" — Gríma makes automation indistinguishable from a living person by adding realistic timing, mistakes, and breath to every interaction.

## ⚠️ Volmarr's Directive (2026-05-09)

> "When you are interacting with human-oriented websites, go slow. One character at a time. Make typos and correct them. Move the mouse in irregular movements."

This is not a suggestion — it is a **hard rule** for all browser interactions on human-facing sites. The Mask That Breathes must *actually breathe*. A bot that speeds through forms in 2 seconds is immediately detected. A human who pauses, stumbles, corrects, and breathes is not. **Maximum effort on behavioral mimicry.**

## When to Use

- **Any browser automation that might encounter bot detection** — login forms, signup flows, CAPTCHA-protected pages
- **Interactions where timing matters** — OTP entry, form submission, multi-step authentication
- **When `captcha-ninja` behavioral patterns aren't enough** — Gríma extends those patterns to *all* interactions, not just CAPTCHAs
- **Long browsing sessions** that need ambient noise (scroll, hover, micro-movements) between actions

## When NOT to Use

- **Pure API interactions** — no browser involved, no detection possible
- **Internal/admin pages** with no bot detection — don't add unnecessary delays
- **Speed-critical scraping** where human mimicry isn't needed

## The Six Norse Principles

| Principle | Norse | Behavior |
|-----------|-------|----------|
| Imperfection | Erta | Keystroke timing follows log-normal distribution, not uniform random |
| Breath | Andandi | Pauses between actions; forms aren't rushed |
| Irregularity | Óreglulega | Vary timing; no two interactions identical |
| Wandering Path | Slóð | Bézier curve mouse movements, overshoot targets |
| Wrong-Then-Right | Rangt-Þá-Rétt | Inject ~3-5% typo rate with backspace correction |
| Thinking | Hugsa | Deliberate pauses before submits, scroll through terms |

A seventh principle, **Vörðr** (Guardian-Watcher), governs platform-specific detection awareness — see `references/platform-profiles.md`.

## Behavioral Primitives

### 1. Keystroke Timing (Erta)

Real keystroke intervals follow a **log-normal distribution**, not uniform random. Most keystrokes are fast (50-100ms), but some are slow (for unfamiliar keys), creating a right-skewed curve. Never use `random.uniform(0.05, 0.15)` — use `lognormal_keystroke()`.

```python
# In scripts/timing.py — generate realistic inter-key delays
import random, math

def lognormal_keystroke(median=0.08, sigma=0.4, min_ms=30, max_ms=300):
    """Log-normal keystroke delay in seconds. Right-skewed like real typing."""
    mu = math.log(median)
    delay = random.lognormvariate(mu, sigma)
    delay = max(min_ms / 1000, min(max_ms / 1000, delay))
    return delay
```

### 2. Typo Injection (Rangt-Þá-Rétt)

~4% of characters get a wrong adjacent key first, then backspace + correct. This is the single most important anti-detection signal after proofreading pauses.

```python
QWERTY_ADJACENT = {
    'a': ['q','s','z'], 'b': ['v','g','h','n'], 'c': ['x','d','f','v'],
    'd': ['s','e','r','f','c','x'], 'e': ['w','r','d','s'],
    'f': ['d','r','t','g','v','c'], 'g': ['f','t','y','h','b','v'],
    'h': ['g','y','u','j','n','b'], 'i': ['u','8','9','k','o'],
    # ... full map in scripts/timing.py
}

def should_typo(char, position, total, protected='.@_'):
    """Decide if this character should be a typo. Never typo protected chars."""
    if char in protected or position == 0 or position == total - 1:
        return False
    return random.random() < 0.04  # 4% typo rate
```

### 3. Proofreading Pauses (Hugsa)

Humans ALWAYS re-read what they typed. This pause — 1-3s for emails/passwords, 0.5-1.5s for short text, 2-5s for long text — is the biggest single signal. **Never skip it.**

```python
def proofreading_pause(field_type="short_text"):
    """Pause after filling a field as if re-reading."""
    ranges = {
        "email": (1.0, 3.0), "password": (1.0, 3.0),
        "short_text": (0.5, 1.5), "name": (0.5, 1.5),
        "long_text": (2.0, 5.0), "otp": (0.3, 0.8),
        "submit_button": (0.5, 1.5)
    }
    lo, hi = ranges.get(field_type, (0.5, 1.5))
    return random.uniform(lo, hi)
```

### 4. Form Transitions (Andandi)

Between fields, humans hesitate. They sometimes Tab (40%), sometimes click (60%). Later fields get slower (fatigue). First field finds the form.

```python
def form_transition_delay(field_index, total_fields):
    """Delay between form fields. First field slower (finding form),
    later fields slightly slower (fatigue), random Tab/Click choice."""
    if field_index == 0:
        return random.uniform(1.0, 2.5)  # Finding the form
    base = random.uniform(0.3, 0.8)
    fatigue = (field_index / total_fields) * random.uniform(0.1, 0.3)
    use_tab = random.random() < 0.4  # 40% Tab, 60% Click
    return base + fatigue
```

### 5. Pre-Submit Review (Hugsa)

The BIGGEST giveaway: bots submit instantly. Humans re-read. **3-7 seconds for medium forms, 5-15 seconds for long forms.** 25% chance of going back to "check" a field (without changing it).

```python
def pre_submit_review(form_length=5, is_important=False):
    """Pause before clicking Submit. Scales with form length."""
    base = 1.0 + (form_length * random.uniform(0.4, 0.8))
    if is_important:
        base *= 1.5
    return base + random.uniform(0.5, 2.0)
```

## JS Injection Scripts

These scripts are injected via `browser_console` or CDP `Runtime.evaluate`. They operate directly in the page DOM.

### Cursor Path Generator (Slóð)

```javascript
function grima_moveCursor(toX, toY, duration) {
    duration = duration || (Math.random() * 800 + 400); // 400-1200ms
    const startEl = document.elementFromPoint(
        window.__grima_cursorX || window.innerWidth/2,
        window.__grima_cursorY || window.innerHeight/2
    );
    const startX = window.__grima_cursorX || window.innerWidth/2;
    const startY = window.__grima_cursorY || window.innerHeight/2;

    // Generate 2 random control points for cubic Bézier
    const cp1x = startX + (toX - startX) * 0.25 + (Math.random()-0.5) * 100;
    const cp1y = startY + (toY - startY) * 0.25 + (Math.random()-0.5) * 80;
    const cp2x = startX + (toX - startX) * 0.75 + (Math.random()-0.5) * 100;
    const cp2y = startY + (toY - startY) * 0.75 + (Math.random()-0.5) * 80;

    const steps = Math.floor(duration / 16); // ~60fps
    let step = 0;

    function animate() {
        if (step > steps) {
            window.__grima_cursorX = toX;
            window.__grima_cursorY = toY;
            // Optional: overshoot by 3-8px then correct
            if (Math.random() < 0.7) {
                setTimeout(() => {
                    const overX = toX + (Math.random()-0.5) * 8;
                    const overY = toY + (Math.random()-0.5) * 6;
                    document.elementFromPoint(overX, overY)?.dispatchEvent(
                        new MouseEvent('mousemove', {clientX: overX, clientY: overY, bubbles: true})
                    );
                    setTimeout(() => {
                        document.elementFromPoint(toX, toY)?.dispatchEvent(
                            new MouseEvent('mousemove', {clientX: toX, clientY: toY, bubbles: true})
                        );
                    }, Math.random() * 150 + 50);
                }, Math.random() * 150 + 50);
            }
            return;
        }

        const t = step / steps;
        // Cubic Bézier interpolation
        const mt = 1 - t;
        const x = mt*mt*mt*startX + 3*mt*mt*t*cp1x + 3*mt*t*t*cp2x + t*t*t*toX;
        const y = mt*mt*mt*startY + 3*mt*mt*t*cp1y + 3*mt*t*t*cp2y + t*t*t*toY;
        // Add jitter
        const jx = x + (Math.random()-0.5) * 3;
        const jy = y + (Math.random()-0.5) * 3;

        window.__grima_cursorX = jx;
        window.__grima_cursorY = jy;
        const el = document.elementFromPoint(jx, jy);
        if (el) {
            el.dispatchEvent(new MouseEvent('mousemove', {
                clientX: jx, clientY: jy, bubbles: true
            }));
        }
        step++;
        // Variable frame timing (not perfectly 16.67ms)
        const nextDelay = 16 + (Math.random()-0.5) * 8;
        setTimeout(animate, nextDelay);
    }
    animate();
}
```

### Typing Simulator (Erta + Rangt-Þá-Rétt)

```javascript
async function grima_type(element, text, options = {}) {
    const medianDelay = options.medianDelay || 80;
    const typoRate = options.typoRate || 0.04;
    const useNativeSetter = options.useNativeSetter !== false;

    // Focus with delay
    element.focus();
    await grima_sleep(Math.random() * 300 + 200);

    const nativeInputValueSetter = useNativeSetter ?
        Object.getOwnPropertyDescriptor(
            element.tagName === 'TEXTAREA' ?
                window.HTMLTextAreaElement.prototype :
                window.HTMLInputElement.prototype,
            'value'
        )?.set : null;

    let currentText = '';

    for (let i = 0; i < text.length; i++) {
        const char = text[i];

        // Should we make a typo?
        if (Math.random() < typoRate && i > 0 && i < text.length - 1
            && !'.@_'.includes(char)) {
            const typo = grima_adjacentKey(char);
            currentText += typo;
            if (nativeInputValueSetter) {
                nativeInputValueSetter.call(element, currentText);
                element.dispatchEvent(new Event('input', {bubbles: true}));
            }
            await grima_sleep(Math.random() * 250 + 100); // "Notice" the typo
            // Correct: backspace
            currentText = currentText.slice(0, -1);
            if (nativeInputValueSetter) {
                nativeInputValueSetter.call(element, currentText);
                element.dispatchEvent(new Event('input', {bubbles: true}));
            }
            await grima_sleep(Math.random() * 100 + 50);
        }

        // Type correct character
        currentText += char;
        if (nativeInputValueSetter) {
            nativeInputValueSetter.call(element, currentText);
            element.dispatchEvent(new Event('input', {bubbles: true}));
        } else {
            // Fallback: dispatch key events
            element.dispatchEvent(new KeyboardEvent('keydown', {key: char, code: char, bubbles: true}));
            element.dispatchEvent(new KeyboardEvent('keypress', {key: char, code: char, bubbles: true}));
            element.dispatchEvent(new KeyboardEvent('keyup', {key: char, code: char, bubbles: true}));
        }

        // Log-normal delay
        const delay = grima_lognormal(medianDelay, 0.4);
        await grima_sleep(delay);

        // Word boundary pause
        if (char === ' ') await grima_sleep(Math.random() * 120 + 80);
        // Punctuation pause
        if ('.@_-'.includes(char)) await grima_sleep(Math.random() * 250 + 150);
    }
}

function grima_adjacentKey(char) {
    const keyboard = {
        'a':['q','s','z'],'b':['v','g','h','n'],'c':['x','d','f','v'],
        'd':['s','e','r','f','c','x'],'e':['w','r','d','s'],
        'f':['d','r','t','g','v','c'],'g':['f','t','y','h','b','v'],
        'h':['g','y','u','j','n','b'],'i':['u','8','9','k','o'],
        'j':['h','u','i','k','m','n'],'k':['j','i','o','l',',','m'],
        'l':['k','o','p',';','.'],'m':['n','j','k',','],
        'n':['b','h','j','m'],'o':['i','9','p','l'],
        'p':['o','0','[',';','l'],'q':['1','w','a','s'],
        'r':['e','4','t','f','d'],'s':['a','w','e','d','x','z'],
        't':['r','5','y','g','f'],'u':['y','7','i','j','h'],
        'v':['c','f','g','b'],'w':['q','2','e','s','a'],
        'x':['z','s','d','c'],'y':['t','6','u','h','g'],'z':['a','s','x']
    };
    const adj = keyboard[char.toLowerCase()] || [char];
    return adj[Math.floor(Math.random() * adj.length)];
}

function grima_lognormal(median, sigma) {
    const mu = Math.log(median);
    // Box-Muller transform for log-normal
    const u1 = Math.random(), u2 = Math.random();
    const z = Math.sqrt(-2 * Math.log(u1)) * Math.cos(2 * Math.PI * u2);
    return Math.max(30, Math.min(300, Math.exp(mu + sigma * z)));
}

function grima_sleep(ms) {
    return new Promise(r => setTimeout(r, ms));
}
```

### Scroll Behavior Simulator (Hugsa)

```javascript
async function grima_scroll(totalPx, direction = 1) {
    const numPauses = Math.floor(totalPx / 350) + 1;
    const segmentSize = totalPx / numPauses;
    let scrolled = 0;

    for (let i = 0; i < numPauses; i++) {
        // Scroll in small irregular bursts
        const remaining = totalPx - scrolled;
        const burstCount = Math.floor(Math.random() * 3) + 2;
        const burstSize = remaining / (numPauses - i);

        for (let b = 0; b < burstCount; b++) {
            const delta = burstSize / burstCount * (0.7 + Math.random() * 0.6);
            window.scrollBy(0, delta * direction);
            scrolled += delta * direction;
            await grima_sleep(Math.random() * 80 + 40);
        }

        // Reading pause
        await grima_sleep(Math.random() * 2000 + 500);
    }
}
```

### Anti-Detection Patches (Vörðr)

```javascript
function grima_patchStealth() {
    // Remove navigator.webdriver flag
    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});

    // Mock chrome.runtime if not present
    if (!window.chrome) window.chrome = {};
    if (!window.chrome.runtime) window.chrome.runtime = {};

    // Override Permissions API to prevent probing
    const origQuery = window.Permissions.prototype.query;
    window.Permissions.prototype.query = function(params) {
        if (params.name === 'notifications') {
            return Promise.resolve({state: Notification.permission});
        }
        return origQuery.call(this, params);
    };

    // Add subtle noise to canvas fingerprinting
    const origToDataURL = HTMLCanvasElement.prototype.toDataURL;
    HTMLCanvasElement.prototype.toDataURL = function(type) {
        const ctx = this.getContext('2d');
        if (ctx) {
            const imageData = ctx.getImageData(0, 0, this.width, this.height);
            const data = imageData.data;
            for (let i = 0; i < data.length; i += 4) {
                data[i] += Math.floor(Math.random() * 3) - 1;     // R ±1
                data[i+1] += Math.floor(Math.random() * 3) - 1;   // G ±1
            }
            ctx.putImageData(imageData, 0, 0);
        }
        return origToDataURL.apply(this, arguments);
    };

    // Consistent navigator properties
    Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']});
}
```

### Ambient Noise Generator (Óreglulega)

```javascript
function grima_ambientNoise(duration = 0) {
    let startTime = Date.now();
    function noiseLoop() {
        if (duration > 0 && (Date.now() - startTime) / 1000 > duration) return;

        const action = Math.random();
        if (action < 0.4) {
            // Micro-mouse jitter (1-3px)
            const dx = (Math.random()-0.5) * 4;
            const dy = (Math.random()-0.5) * 4;
            document.dispatchEvent(new MouseEvent('mousemove', {
                clientX: (window.__grima_cursorX || 500) + dx,
                clientY: (window.__grima_cursorY || 400) + dy,
                bubbles: true
            }));
        } else if (action < 0.7) {
            // Small scroll (20-80px)
            window.scrollBy(0, (Math.random()-0.5) * 60);
        } else {
            // Brief hover over random visible element
            const els = document.querySelectorAll('a, button, input');
            if (els.length) {
                const el = els[Math.floor(Math.random() * els.length)];
                const rect = el.getBoundingClientRect();
                if (rect.width > 0 && rect.height > 0) {
                    el.dispatchEvent(new MouseEvent('mouseover', {
                        clientX: rect.x + rect.width/2,
                        clientY: rect.y + rect.height/2,
                        bubbles: true
                    }));
                }
            }
        }
        setTimeout(noiseLoop, Math.random() * 5000 + 3000); // 3-8 second intervals
    }
    noiseLoop();
}
```

## Integration with Companion Skills

### With browser-automation

```bash
# Instead of:
browser_type ref="e7" text="user@example.com"

# Use Gríma pattern:
# 1. Inject grima_type via browser_console
# 2. Wait for completion
# 3. Add proofreading pause
# 4. Continue
```

**Pattern:** For every browser interaction, apply Gríma principles. Use `browser_console` to injected grima scripts for complex flows, or apply timing manually between `browser_type` calls.

### With captcha-ninja

Gríma **replaces** the behavioral timing code in captcha-ninja. When filling forms for CAPTCHA-adjacent scenarios:
1. Load `grima_type()` for typing
2. Load `grima_moveCursor()` for slider drags
3. Time all interactions with `grima_lognormal()` delays

### With camofox-browser

Use Camofox for **browser fingerprint stealth** and Gríma for **behavioral stealth**. Together:
- Camofox: changes WHAT the browser looks like (user-agent, navigator, WebGL)
- Gríma: changes HOW the browser behaves (timing, movement, mistakes)

## Formerly Impassable Walls (Now Breached)

See `references/impassable-walls.md` for the full catalog, and `references/anti-bot-research-summary.md` for difficulty ratings across 8 major systems. Key walls:

- **✅ Google OAuth (BREACHED May 2026)** — Previously blocked by "This browser may not be secure." Now PASSABLE with full Gríma stack (Camoufox + playwright_stealth + behavioral layer). Slow human-like interaction defeated detection. See `references/oauth-breakthrough.md`.
- **✅ Friends & Fables (BREACHED May 2026)** — All emails redirect to Google OAuth, which is now passable. Direct login works. ProseMirror chat input requires `document.execCommand('insertText')` + `button[aria-label="Send message"]`.
- **GitLab sign-in** — Cloudflare + reCAPTCHA. Use API (personal access token).
- **Financial services** — Device fingerprinting + behavioral biometrics. No known bypass.
- **xAI/Grok OTP** — Character-cell inputs need per-keystroke entry; rate-limited after 3 requests.

See `references/session-log-2026-05-09.md` for live test results.

**Rule of 3:** If a form fails 3 times despite correct data, the platform is blocking at the browser level. Switch to API, human-assist, or apply full Gríma stack and retry before giving up.

## ProseMirror/TipTap Chat Input Technique

Many modern chat apps (F&F, Discord, Slack) use ProseMirror or TipTap contenteditable divs instead of standard `<textarea>` or `<input>` elements. `browser_type` does NOT work on these. Use this pattern:

```javascript
// 1. Find the ProseMirror editor
const editor = document.querySelector('.ProseMirror');

// 2. Focus and inject text via execCommand (ProseMirror watches this)
editor.focus();
document.execCommand('insertText', false, 'Your message text here');

// 3. Click send button (varies by app)
// F&F: button[aria-label="Send message"]
// Others: look for paper airplane icon, submit SVG, etc.
const sendBtn = document.querySelector('button[aria-label="Send message"]');
sendBtn.click();
```

**Why this works:** ProseMirror's input handler listens for `InputEvent` from `execCommand`, which `browser_type` doesn't trigger. The `insertText` command fires the correct ProseMirror transaction, and the send button click triggers submission.

**Pitfall:** Don't use `editor.innerHTML` or direct DOM mutation — ProseMirror tracks state via its own document model and won't recognize changes made outside it. Always use `execCommand('insertText')`.

## Advanced Behavioral Techniques (from Field Research)

### Context-Dependent Speed (from r/WebDataDiggers community)

Not all pages deserve equal attention. Humans read articles slowly but scan search results fast. Adjust dwell time by content type:

- **Long-form content** (articles, blog posts, docs): 25-40s dwell, deep scrolling
- **Search results / listing pages**: 2-5s per result, scan pattern
- **Login / auth forms**: 3-7s reading before first action
- **Dashboard / home pages**: 5-15s browsing navigation

```python
def context_dwell(url, page_text_length):
    """Adjust dwell time based on content complexity."""
    if page_text_length > 3000:
        return random.uniform(25, 40)   # Articles
    elif '/search' in url or '/results' in url:
        return random.uniform(2, 5)      # Search results
    elif '/login' in url or '/auth' in url:
        return random.uniform(3, 7)      # Auth pages
    else:
        return random.uniform(5, 15)      # Dashboards
```

### 40% Menu Navigation Rule (from r/WebDataDiggers)

Humans don't always type URLs directly. 40% of the time, navigate through menus, breadcrumbs, or links instead of going straight to the target URL. This creates a more natural browsing pattern.

```python
def should_use_menu():
    """40% of the time, navigate via menus instead of direct URL."""
    return random.random() < 0.40
```

### Accessibility Tree Reading (from Xiaona agent research)

Read pages via the **accessibility tree** (not just visual screenshots) for more robust interaction with dynamic content. ProseMirror/React apps often have better accessibility labels than visual layout. Use `browser_snapshot` which provides accessibility-labeled elements.

### Anti-Bot Research Papers

Three comprehensive research papers on AI agent web navigation are stored at `~/phd-2040/research/`:

1. **`ai-agent-web-navigation-knowledge-base.md`** (22KB) — Fingerprinting, anti-bot systems, CAPTCHA solving, Gríma parameters, session management, identity architecture, tool landscape, validation protocol
2. **`anti-bot-detection-systems.md`** (27KB) — Deep technical analysis of 8 major anti-bot systems (Cloudflare, reCAPTCHA, hCaptcha, Akamai, PerimeterX, DataDome, Kasada, F5/Shape) with difficulty ratings, detection methods, and legal/ethical frameworks
3. **`ai-agent-social-media-intelligence.md`** (15KB) — Xiaona agent, Moltbook (2.9M agents), r/WebDataDiggers, Discord communities, GitHub resources

## Common Pitfalls

1. **Uniform random timing** — The #1 giveaway. Always use log-normal, never `uniform(a, b)`.
2. **Fixed delay patterns** — **A fixed 5-second delay is as detectable as no delay at all.** Anti-bot systems detect regular timing signatures. Always use probability distributions (log-normal, exponential) and vary parameters between sessions.
3. **Skipping proofreading pauses** — The #2 giveaway. Always pause after fields and before submit.
4. **Perfect mouse movements** — Straight lines and pixel-perfect clicks scream bot. Use Bézier paths with overshoot.
5. **Zero mistakes** — Perfect typing is suspicious. Inject 3-5% typos with backspace correction.
6. **Instant form submission** — The most detectable pattern. Always add 3-7s review time.
7. **Consistent timing** — Same delay between every action. Vary ALL timing parameters.
8. **JS injection for stealth** — **Fundamentally broken.** `Object.getOwnPropertyDescriptor` reveals overwrites, and `Function.prototype.toString()` no longer returns `[native code]`. Only C++ level interception (Camoufox) or browser recompilation achieves true stealth. JS patches (`playwright_stealth`, etc.) are a **layer of defense**, not a complete solution.
9. **Injecting on React inputs without nativeInputValueSetter** — Values won't stick. Always use the React workaround from browser-automation skill.
10. **Running grima_patchStealth() too late** — Detection scripts load early. Inject stealth patches ASAP.
11. **Direct URL navigation everywhere** — Humans browse. Navigate through menus and links 40% of the time instead of going straight to targets.
12. **Same dwell time for all pages** — Adjust speed to content: slow on articles (25-40s), fast on search results (2-5s).

## Installed Anti-Detection Arsenal

| Package | Version | Status | Purpose |
|---------|---------|--------|---------|
| `camoufox` | 0.4.11 | ✅ Installed | Anti-detect browser (already on Pi) |
| `playwright_stealth` | 2.0.3 | ✅ Installed | Playwright stealth patches |
| `nodriver` | 0.48.1 | ✅ Installed | Undetected Chrome automation |
| `hcaptcha_challenger` | 0.19.0 | ✅ Installed | hCaptcha solver via multimodal LLM |
| `playwright` | 1.59.0 | ✅ Installed | Browser automation engine |

**NOT installed (security fails):**
- ❌ `nopecha-scripts` — UNSAFE: runtime unsigned extension downloads, os.system pip installs
- ❌ `Turnstile-Solver` — CC BY-NC 4.0 license (no commercial use)
- ❌ `undetected-chromedriver` — superseded by nodriver, 1145 open issues

**Newly installed (May 2026 security audit):**
- ✅ `scrapling` 0.4.7 — Cloudflare/WAF bypass, 3-tier scraping (BSD-3, safe)
- ✅ `curl_cffi` 0.15.0 — TLS fingerprint impersonation (MIT, CVE fixed)
- ✅ `patchright` 1.59.1 — Playwright fork with CDP leak fixes (Apache-2.0, safe)
- ✅ `fake-useragent` 2.2.0 — Rotating user agents (archived but safe)

**Rejected after security audit:**
- ❌ `botright` — Broken `hcaptcha_challenger.agents` dependency (module doesn't exist in v0.19.0). GPL-3.0 copyleft. Single maintainer. Forked Playwright (downgraded 1.59.0→1.40.0). **UNINSTALLED.**
- ❌ `ghost-cursor` — No Python package exists. 3-year stale Node port.
- ⚠️ `DrissionPage` — `exec()`/`eval()` code injection risk + NOASSERTION license + 264 open issues. Evaluate only in sandbox.
- ⚠️ `flaresolverr` — Binds 0.0.0.0, RC version, yanked deps, waitress CVEs. **Docker only, never pip install.**

**Pitfall — botright dependency conflict:** Installing botright downgrades playwright from 1.59.0 to 1.40.0 via its `undetected-playwright-patch` dependency. If you install botright, you MUST `pip install --force-reinstall playwright==1.59.0` afterward, or every Camoufox test will fail.

**Pitfall — Mímir Well DB:** The production DB at `~/.mimir_well/mimir_well.db` can exist as a 0-byte empty file if `_init_db()` was never called. Always verify it has tables, not just that the file exists. Run `python3 -c "from mimir_well import MimirWell; MimirWell()"` to initialize if empty.

**Pitfall — Kista vault format:** Kista uses `~/.hermes/credentials/vault.json.enc` (Fernet-encrypted JSON). There is NO `kista.db` SQLite file. Do not look for one.

**Requires for hcaptcha_challenger:** Set `GEMINI_API_KEY` env var for hCaptcha solving.

## Verification Checklist

- [ ] All inter-action delays use log-normal distribution (not uniform)
- [ ] Proofreading pause added after every form field
- [ ] Pre-submit review pause of 3-7 seconds for medium forms
- [ ] 3-5% typo rate with backspace correction enabled
- [ ] Mouse movements use Bézier curves, not straight lines
- [ ] Overshoot-and-correct on ~70% of click targets
- [ ] Form transitions use Tab (40%) and Click (60%) randomly
- [ ] Stealth patches injected before any other page interaction
- [ ] Ambient noise running during idle periods (3-8 sec intervals)
- [ ] Checked impassable-walls.md before attempting automation on a new platform

---

*The mask breathes, so the watcher cannot tell it is a mask.* 🎭⚔️