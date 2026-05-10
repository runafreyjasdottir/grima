---
name: grima
description: Use when browser automation needs human-like behavior. Injects realistic timing, typos, cursor paths, and pauses into any browser interaction to evade bot detection.
version: 1.0.0
author: Rúnhild Svartdóttir, Mythic Engineering
license: MIT
metadata:
  hermes:
    tags: [browser, automation, stealth, bot-detection, human-mimicry, timing, anti-detection]
    related_skills: [browser-automation, captcha-ninja, camofox-browser]
---

# Gríma — The Mask That Breathes

Behavioral layer for human-mimicry in browser automation. Named for the Old Norse word for "mask" — Gríma makes automation indistinguishable from a living person by adding realistic timing, mistakes, and breath to every interaction.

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

## Known Impassable Walls

See `references/impassable-walls.md` for the full catalog. Key walls:

- **Google OAuth on third-party sites** — "This browser may not be secure." Use email/password instead.
- **GitLab sign-in** — Cloudflare + reCAPTCHA. Use API (personal access token).
- **Financial services** — Device fingerprinting + behavioral biometrics. No known bypass.
- **Friends & Fables (fables.gg)** — OTP invalidation for detected bots. Use human auth + invite.

**Rule of 3:** If a form fails 3 times despite correct data, the platform is blocking at the browser level. Switch to API, human-assist, or accept the limitation.

## Common Pitfalls

1. **Uniform random timing** — The #1 giveaway. Always use log-normal, never `uniform(a, b)`.
2. **Skipping proofreading pauses** — The #2 giveaway. Always pause after fields and before submit.
3. **Perfect mouse movements** — Straight lines and pixel-perfect clicks scream bot. Use Bézier paths with overshoot.
4. **Zero mistakes** — Perfect typing is suspicious. Inject 3-5% typos with backspace correction.
5. **Instant form submission** — The most detectable pattern. Always add 3-7s review time.
6. **Consistent timing** — Same delay between every action. Vary ALL timing parameters.
7. **Injecting on React inputs without nativeInputValueSetter** — Values won't stick. Always use the React workaround from browser-automation skill.
8. **Running grima_patchStealth() too late** — Detection scripts load early. Inject stealth patches ASAP.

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