# Gríma — Architecture Document

**Codename:** Gríma (Old Norse: "mask, visor")  
**Architect:** Rúnhild Svartdóttir, Mythic Engineering  
**Date:** 2026-05-09  
**Status:** Design Complete — Ready for Implementation

---

## 1. Design Philosophy

Gríma is the **behavioral layer** for human-mimicry in browser automation. Where `browser-automation` defines *WHAT* to interact with (elements, forms, navigation) and `captcha-ninja` defines *HOW TO SOLVE* specific challenges, Gríma defines *HOW TO BEHAVE* during all interactions — the timing, rhythm, mistakes, and breath that make automation indistinguishable from a living person.

The six Norse principles:

| Principle | Norse | Meaning |
|-----------|-------|---------|
| Imperfection | Erta | Keystroke timing follows log-normal distribution, not uniform |
| Breath | Andandi | Pauses between actions; forms aren't rushed |
| Irregularity | Óreglulega | Vary timing; no two interactions identical |
| Wandering Path | Slóð | Bézier curve mouse movements; overshoot targets |
| Wrong-Then-Right | Rangt-Þá-Rétt | Inject ~3-5% typo rate with backspace correction |
| Thinking | Hugsa | Deliberate pauses before submits; scroll through terms |
| Guardian-Watcher | Vörðr | Counter-detection methods per platform |

**Key insight from existing skills:** The `captcha-ninja` skill already contains substantial behavioral code (keystroke timing, typo injection, proofreading pauses). Gríma **absorbs** and **generalizes** this — extending it from CAPTCHA-specific scenarios to ALL browser interactions. The `captcha-ninja` skill should eventually reference Gríma as its behavioral engine.

---

## 2. File Structure

```
~/.hermes/skills/software-development/grima/
├── SKILL.md                              # Main skill document (this skill)
├── ARCHITECTURE.md                       # This file — design rationale
├── scripts/
│   ├── timing.py                         # Python timing distribution generators
│   ├── cursor_path.py                    # Bézier cursor path generation
│   └── fingerprint_noise.py             # Browser fingerprint randomization helpers
└── references/
    ├── platform-profiles.md              # Per-platform behavior tuning
    ├── impassable-walls.md              # Catalog of platforms that block all automation
    └── detection-methods.md             # Known bot-detection techniques and countermeasures
```

---

## 3. Module Design — What Goes Where

### 3.1 SKILL.md — The Core Document (~10-12k chars)

The SKILL.md is the primary interface. It should contain:

- **Frontmatter** (name, description, tags, version, related_skills)
- **Overview** — What Gríma is, the six principles, relationship to companion skills
- **When to Use** — Trigger conditions for loading Gríma
- **Behavioral Primitives** — Core patterns with inline code
  - Keystroke timing (log-normal distribution)
  - Typo injection (Rangt-Þá-Rétt)
  - Proofreading pauses (Hugsa)
  - Form transition patterns (Andandi)
- **JS Injection Scripts** — Ready-to-use browser console snippets
  - Cursor path generator (Slóð)
  - Typing simulator
  - Scroll behavior simulator
- **Integration Patterns** — How to compose with browser-automation and captcha-ninja
- **Common Pitfalls** — What not to do
- **Verification Checklist**

### 3.2 scripts/timing.py — Python Timing Distributions

Standalone Python module. Can be imported by any skill or run as a standalone script to generate timing files.

### 3.3 scripts/cursor_path.py — Bézier Curve Generation

Standalone Python module. Generates human-like cursor paths as coordinate sequences that can be injected via CDP or browser_console.

### 3.4 scripts/fingerprint_noise.py — Fingerprint Noise

Generates randomized but consistent browser fingerprint parameters (viewport size offsets, timezone offsets, font lists, etc.)

### 3.5 references/platform-profiles.md — Platform Behavior Tuning

Per-platform tuning: which behaviors matter most, which detection methods each platform uses, recommended timing parameters.

### 3.6 references/impassable-walls.md — Known Impassable Walls

Catalog of platforms that block ALL automation regardless of behavioral layer. This is the "give up immediately" list.

### 3.7 references/detection-methods.md — Detection Technique Catalog

Detailed catalog of known bot-detection methods and their countermeasures. Sourced from both existing skills and new research.

---

## 4. Function Signatures

### 4.1 Python Timing Distribution Helpers (`scripts/timing.py`)

```python
"""
timing.py — Human-mimicry timing distributions for browser automation.
Generated timings follow empirically-grounded distributions, NOT uniform random ranges.

All timings in seconds unless noted.
"""

import random
import math
from typing import List, Tuple, Optional


def lognormal_keystroke(
    median: float = 0.08,
    sigma: float = 0.4,
    min_ms: int = 30,
    max_ms: int = 300
) -> float:
    """
    Generate a single keystroke delay in seconds.

    Uses log-normal distribution (Erta principle):
    - Real keystroke intervals are right-skewed; most are fast, some are slow
    - median: geometric mean in seconds (~80ms for typical typing)
    - sigma: shape parameter (~0.4 for moderate variance)
    - Clamped to [min_ms, max_ms] to avoid extremes

    Returns: float, delay in seconds
    """
    ...


def keystroke_sequence(
    text: str,
    median: float = 0.08,
    sigma: float = 0.4,
    word_pause_range: Tuple[float, float] = (0.08, 0.25),
    punctuation_pause_range: Tuple[float, float] = (0.15, 0.40),
    special_char_slower: bool = True
) -> List[float]:
    """
    Generate a sequence of inter-keystroke delays for typing `text`.

    Applies:
    - Log-normal base timing (Erta)
    - Slower timing for special chars like @, _, . (mental lookup)
    - Word-boundary pauses (Andandi — breath between words)
    - Punctuation pauses (Hugsa — mental pause for punctuation)

    Args:
        text: The text to generate timings for
        median: Base median inter-key delay in seconds
        sigma: Log-normal shape parameter
        word_pause_range: (min, max) pause after spaces
        punctuation_pause_range: (min, max) pause after . , @ _ etc.
        special_char_slower: Whether to slow down on special characters

    Returns: List of delay values in seconds, one per character
    """
    ...


def inject_typos(
    text: str,
    error_rate: float = 0.04,
    protected_chars: str = '.@_',
    adjacent_keys: Optional[dict] = None
) -> List[Tuple[str, bool, float]]:
    """
    Inject typos into text following the Rangt-Þá-Rétt principle.

    Returns a sequence of actions:
    - (char, is_typo, correction_delay) for each character position

    Typo types (weighted):
    - 60% adjacent key (e.g., 'e' → 'r')
    - 20% transposition (e.g., 'teh' → 'the')
    - 10% omission-then-insert (e.g., 'acount' → 'account')
    - 10% double-then-delete (e.g., 'succcess' → 'success')

    Args:
        text: Original text
        error_rate: Probability of typo per character (default 4%, range 3-5%)
        protected_chars: Characters that should never be typoed (email @, dots)
        adjacent_keys: QWERTY adjacency map (default: standard QWERTY)

    Returns: List of (char, is_typo, correction_delay_seconds) tuples
    """
    ...


def proofreading_pause(
    field_type: str = "short_text",
    custom_range: Optional[Tuple[float, float]] = None
) -> float:
    """
    Generate a proofreading/reading-back pause duration (Hugsa principle).

    Field type determines typical pause:
    - "email" or "password": 1.0-3.0s (verifying correctness)
    - "short_text" or "name": 0.5-1.5s (quick scan)
    - "long_text" or "textarea": 2.0-5.0s (actual proofreading)
    - "otp": 0.3-0.8s (quick verify, but still a pause)
    - "submit_button": 0.5-1.5s (final hesitation)

    Returns: float, pause duration in seconds
    """
    ...


def form_transition_delay(
    field_index: int,
    total_fields: int,
    method: str = "random"
) -> float:
    """
    Generate delay between form fields (Andandi — breath between actions).

    Later fields get slightly longer delays (fatigue effect).
    First field gets extra time (finding the form).

    Args:
        field_index: 0-based index of the field about to be filled
        total_fields: Total number of fields in the form
        method: "random" (choose tab or click randomly) or "click" or "tab"

    Returns: float, transition delay in seconds
    """
    ...


def page_load_pause(
    expected_complexity: str = "medium"
) -> float:
    """
    Generate a pause after page load (Andandi — human reading the page).

    Complexity-based:
    - "simple": 1.5-3.0s (login page, simple form)
    - "medium": 3.0-6.0s (dashboard, settings page)
    - "complex": 5.0-12.0s (terms of service, long article)
    - "familiar": 0.5-2.0s (page the user has seen before)

    Returns: float, pause duration in seconds
    """
    ...


def pre_submit_review(
    form_length: int = 5,
    is_important: bool = False
) -> float:
    """
    Generate pre-submission review pause (Hugsa principle).

    The single biggest anti-detection signal: robots submit instantly,
    humans re-read their form. Duration scales with form length.

    Args:
        form_length: Number of fields in the form
        is_important: Whether this is a critical submission (signup, payment)

    Returns: float, pause duration in seconds
    """
    ...


def scroll_reading_pause(
    content_length: str = "medium",
    is_scrolling_terms: bool = False
) -> List[float]:
    """
    Generate a sequence of scroll-then-pause durations (Hugsa — reading).

    Simulates a human scrolling through content at variable speed
    with natural reading pauses.

    Args:
        content_length: "short" (2-3 pauses), "medium" (4-6), "long" (8-12)
        is_scrolling_terms: If scrolling ToS/agreements (slower, more pauses)

    Returns: List of (scroll_px, pause_seconds) pairs
    """
    ...
```

### 4.2 Python Cursor Path Generation (`scripts/cursor_path.py`)

```python
"""
cursor_path.py — Human-like Bézier cursor path generation.

Generates realistic mouse movement paths from point A to point B
that mimic human hand movements — curved, imprecise, with overshoot.
"""

import random
import math
from typing import List, Tuple


def generate_bezier_path(
    start: Tuple[float, float],
    end: Tuple[float, float],
    steps: int = 0,
    control_points: int = 2,
    overshoot: bool = True,
    jitter: float = 1.5
) -> List[Tuple[float, float]]:
    """
    Generate a Bézier curve path between two points with human-like noise.

    Slóð principle: humans don't move in straight lines.
    The path curves, jitters, and optionally overshoots.

    Args:
        start: (x, y) starting coordinates
        end: (x, y) target coordinates
        steps: Number of waypoints (0 = auto-calculate based on distance)
        control_points: Number of intermediate control points (2 = cubic)
        overshoot: Whether to overshoot and correct (default True)
        jitter: Y-axis noise in pixels (default 1.5, human hand wobble)

    Returns: List of (x, y) coordinate pairs
    """
    ...


def generate_click_sequence(
    start: Tuple[float, float],
    target: Tuple[float, float],
    target_size: Tuple[float, float] = (100, 40),
    hover_first: bool = True
) -> List[Tuple[float, float, float]]:
    """
    Generate a complete click sequence: move → hover → click.

    Returns a sequence of (x, y, delay_seconds) tuples representing:
    1. Mouse movement to target vicinity
    2. Small hover motion near target
    3. Slight offset click (not dead-center)

    Args:
        start: Starting cursor position
        target: Target element center
        target_size: (width, height) of target element for offset calculation
        hover_first: Whether to hover before clicking (default True)

    Returns: List of (x, y, delay_seconds) waypoints
    """
    ...


def generate_scroll_path(
    total_distance: float,
    direction: str = "down",
    num_scrolls: int = 0
) -> List[Tuple[float, float]]:
    """
    Generate a sequence of scroll deltas that mimic human scrolling.

    Humans scroll in irregular bursts, not smooth constant motion.

    Args:
        total_distance: Total pixels to scroll
        direction: "up" or "down"
        num_scrolls: Number of scroll gestures (0 = auto-calculate)

    Returns: List of (delta_pixels, pause_seconds) pairs
    """
    ...


def generate_drag_path(
    start: Tuple[float, float],
    end: Tuple[float, float],
    duration: float = 2.5
) -> List[Tuple[float, float, float]]:
    """
    Generate human-like slider drag path for CAPTCHA sliders.

    Used by captcha-ninja for slider CAPTCHA bypass.

    Args:
        start: (x, y) drag start point
        end: (x, y) drag end point
        duration: Total drag duration in seconds

    Returns: List of (x, y, delay_seconds) waypoints with micro-pauses
    """
    ...
```

### 4.3 Python Fingerprint Noise (`scripts/fingerprint_noise.py`)

```python
"""
fingerprint_noise.py — Browser fingerprint randomization helpers.

Vörðr principle: don't just act human, look human.
Generates consistent-but-varied browser fingerprint parameters
that reduce detection risk across sessions.
"""

from typing import Dict, List, Tuple
import random


def generate_viewport_offset(
    base_width: int = 1920,
    base_height: int = 1080
) -> Tuple[int, int]:
    """
    Generate slightly randomized viewport dimensions.

    Real browsers match common screen resolutions exactly, not random sizes.
    Picks from a weighted distribution of real-world viewport sizes.

    Args:
        base_width: Desired base width
        base_height: Desired base height

    Returns: (width, height) tuple — a real-world viewport size close to the base
    """
    ...


def generate_timezone_offset(
    real_offset: int = None,
    fuzz_range: int = 0
) -> Dict[str, str]:
    """
    Generate timezone parameters for browser config.

    Args:
        real_offset: Real UTC offset in minutes (e.g., -420 for PDT)
        fuzz_range: Minutes of fuzz to add (usually 0 — timezone must match locale)

    Returns: Dict with timezoneId, timezone, and locale-consistent offset
    """
    ...


def generate_font_list(
    os_type: str = "linux"
) -> List[str]:
    """
    Generate a realistic font list for navigator.plugins.

    Ordered to match real browser fingerprint patterns.

    Args:
        os_type: "linux", "macos", or "windows"

    Returns: Realistic font list matching the OS
    """
    ...


def generate_webgl_noise(
    vendor: str = None,
    renderer: str = None
) -> Dict[str, str]:
    """
    Generate slightly noise-injected WebGL parameters.

    Returns: Dict with WEBGL_debug_renderer_info values
    """
    ...


def generate_navigator_overrides(
    platform: str = "Win32",
    language: str = "en-US"
) -> Dict[str, str]:
    """
    Generate navigator property overrides for anti-detection.

    Returns: Dict of navigator.* property overrides including:
    - platform, language, languages, hardwareConcurrency, deviceMemory
    - Connection type and speed
    """
    ...
```

---

## 5. JS Injection Script Categories

These are browser-console-compatible scripts stored in SKILL.md as code blocks. They can be injected via `browser_console` or CDP `Runtime.evaluate`.

### 5.1 Cursor Path Injection (`grima_cursor_path.js`)

```javascript
/**
 * Inject a human-like cursor movement into the page.
 * Uses quadratic Bézier curves with random control points.
 * Inject via: browser_console or CDP Runtime.evaluate
 *
 * @param {number} toX - Target X position
 * @param {number} toY - Target Y position
 * @param {number} duration - Total movement time in ms (default: random 400-1200)
 * @param {boolean} overshoot - Whether to overshoot then correct (default: true)
 */
function grima_moveCursor(toX, toY, duration, overshoot = true) {
    // Get current cursor position from a tracker element
    // Generate Bézier path with random midpoints
    // Dispatch mousemove events along the path
    // If overshoot, move past target by 3-8px then correct
    // ... (full implementation in SKILL.md)
}
```

### 5.2 Typing Simulator (`grima_type.js`)

```javascript
/**
 * Simulate human-like typing into an input element.
 * Dispatches keydown, keypress, input, keyup events with
 * log-normal timing distribution.
 *
 * @param {HTMLElement} element - Target input/textarea
 * @param {string} text - Text to type
 * @param {Object} options - Timing options
 * @param {number} options.medianDelay - Median inter-key delay in ms
 * @param {number} options.typoRate - Probability of typo per char (0.03-0.05)
 * @param {boolean} options.useNativeInputSetter - Use for React inputs
 */
async function grima_type(element, text, options = {}) {
    // 1. Focus the element with a small delay
    // 2. For each character:
    //    a. Decide if typo (options.typoRate probability)
    //    b. If typo: type wrong adjacent key, wait 100-300ms, backspace
    //    c. Log-normal delay between keystrokes
    //    d. Longer pauses at word boundaries and punctuation
    // 3. Dispatch via nativeInputValueSetter for React compatibility
    // ... (full implementation in SKILL.md)
}
```

### 5.3 Scroll Behavior Simulator (`grima_scroll.js`)

```javascript
/**
 * Simulate human-like scrolling behavior.
 * Dispatches wheel events with variable delta and pauses.
 *
 * @param {number} totalDistance - Total pixels to scroll
 * @param {number} direction - 1 for down, -1 for up
 * @param {number} numPauses - Number of reading pauses (0 = auto)
 */
async function grima_scroll(totalDistance, direction = 1, numPauses = 0) {
    // Humans scroll in irregular bursts with pauses to read
    // Generate scroll deltas: small-medium-large-medium-small pattern
    // Insert reading pauses every 200-600px of scrolling
    // Each pause lasts 0.5-3.0 seconds
    // ... (full implementation in SKILL.md)
}
```

### 5.4 Form Filling Orchestrator (`grima_form_fill.js`)

```javascript
/**
 * Orchestrate human-like form filling across an entire form.
 * Coordinates typing, tabbing, clicking, and proofreading.
 *
 * @param {Array} fields - Array of {element, value, type} objects
 * @param {Object} options - Behavioral options
 */
async function grima_fillForm(fields, options = {}) {
    // 1. Pre-form pause (1.5-3.5s) — human surveys the form first
    // 2. For each field:
    //    a. Transition (tab or click, 60/40 split)
    //    b. Focus pause (0.2-0.5s)
    //    c. Type with grima_type()
    //    d. Proofreading pause (varies by field type)
    // 3. Pre-submit review (3-7s for medium forms)
    // 4. 25% chance of going back to "re-check" a field
    // 5. Final hesitation (0.5-1.5s) before clicking submit
    // ... (full implementation in SKILL.md)
}
```

### 5.5 Anti-Detection Patches (`grima_stealth.js`)

```javascript
/**
 * Apply runtime stealth patches to reduce bot detection.
 * Patch navigator.webdriver, chrome runtime, and permissions API.
 * Should be injected as EARLY as possible (page load, before any detection scripts).
 */
function grima_patchStealth() {
    // 1. Remove navigator.webdriver flag
    // 2. Mock chrome.runtime if not present
    // 3. Override Permissions API to avoid probing
    // 4. Add noise to canvas fingerprinting
    // 5. Normalize plugin/mimeTypes
    // ... (full implementation in SKILL.md)
}
```

### 5.6 Behavioural Noise Generator (`grima_noise.js`)

```javascript
/**
 * Generate ambient behavioral noise on a page.
 * Periodically fires low-level human-like events (micro-movements, scrolls)
 * to keep detection systems convinced a human is present.
 *
 * @param {number} duration - How long to run noise (seconds, 0 = indefinite)
 */
function grima_ambientNoise(duration = 0) {
    // Every 3-8 seconds, pick a random micro-action:
    // - Subtle mouse jitter (1-3px, 200-500ms)
    // - Small scroll (20-80px)
    // - Brief hover over a random visible element
    // - Micro-scroll correction (5-10px opposite direction)
    // These keep "idle" detection from triggering
    // ... (full implementation in SKILL.md)
}
```

---

## 6. Platform-Specific Behavior Profiles

Each platform has different detection sensitivity. The profiles define `grima_` function parameters per platform.

### Profile Schema

```yaml
platform_name:
  detection_level: low | medium | high | extreme
  known_techniques:
    - technique_name: brief description
  timing:
    keystroke_median_ms: 80        # Base typing speed
    keystroke_sigma: 0.4            # Log-normal variance
    typo_rate: 0.04                 # 4% typo rate
    pre_submit_pause_s: [3, 7]      # Range for pre-submit review
  cursor:
    overshoot: true                 # Whether to overshoot targets
    hover_before_click: true        # Hover 300-800ms before click
    jitter_px: 1.5                  # Y-axis jitter
  scroll:
    read_pause_s: [0.5, 3.0]       # Pause range while reading
    terms_scroll: true              # Must scroll through ToS
  special:
    - behavior_note: string
```

### Platforms to Profile

See `references/platform-profiles.md` for full details. Summary:

1. **Google Services** — detection_level: extreme. Keystroke timing + canvas fingerprint + navigator.webdriver.
2. **Cloudflare-Protected Sites** — detection_level: high. JS challenge execution timing.
3. **Financial Services** (banks, crypto) — detection_level: extreme. Device fingerprinting + behavioral biometrics.
4. **Social Media** (Twitter, Instagram, TikTok) — detection_level: high. API + browser dual detection.
5. **E-Commerce** (Amazon, Shopify stores) — detection_level: medium. Cart/checkout timing checks.
6. **SaaS/Auth Portals** (Auth0, Okta) — detection_level: medium. Login timing + rate limiting.
7. **Chinese Platforms** (Tencent, Alibaba) — detection_level: extreme. GeeTest + phone verification.
8. **AI Services** (OpenAI, Anthropic) — detection_level: medium. reCAPTCHA + session behavior.
9. **Generic Low-Security** — detection_level: low. Minimal detection, basic timing sufficient.

---

## 7. Known Impassable Walls Catalog

See `references/impassable-walls.md` for full details. These platforms **block ALL automation** regardless of Gríma's behavioral layer. Do not attempt — switch to API, human-assist, or residential proxy.

### Current Catalog

| Platform | Block Type | Suggested Alternative |
|----------|-----------|----------------------|
| Friends & Fables (fables.gg) | OTP invalidation for detected bots | Human auth, then invite |
| Google OAuth on third-party sites | "This browser may not be secure" | Email/password auth instead |
| GitLab sign-in (gitlab.com) | Cloudflare + reCAPTCHA on auth pages | API via personal access token |
| DeepSeek signup | GeeTest slider (residential proxy required) | API access |
| TurboSquid (via headless) | Cloudflare challenge on headless | Use Camofox or CDP on display |

### Detection Signals That Cannot Be Fully Masked

- **TCP/IP fingerprint** — OS-level packet timing
- **TLS fingerprint (JA3/JA4)** — Cipher suite ordering reveals automation libraries
- **WebRTC local IP leak** — Reveals internal network configuration
- **Battery API probing** — Can detect headless environments
- **Screen resolution + DPI combo** — Unusual combos trigger flags
- **Canvas + WebGL rendering hash** — Consistent across sessions = bot

---

## 8. Relationship to Companion Skills

### browser-automation (technical layer)
Gríma **complements** browser-automation. Where browser-automation says:
```
browser_type ref="e7" text="user@example.com"
```
Gríma says: "type it character-by-character with log-normal delays, inject a 4% typo rate, add a proofreading pause afterward, and tab to the next field with variable delay."

Use Gríma patterns **between** browser-automation tool calls. The behavioral layer wraps every interaction.

### captcha-ninja (CAPTCHA-specific)
Gríma **absorbs and generalizes** the behavioral code from captcha-ninja. The `human_type()` and `human_form_fill()` functions in captcha-ninja should reference Gríma's timing distributions instead of implementing their own. Over time, captcha-ninja should delegate all behavioral timing to Gríma.

### camofox-browser (anti-detection browser)
Camofox handles the **browser fingerprint layer** (which browser, which navigator properties). Gríma handles the **behavioral layer** (how you interact within the browser). They are complementary — use both together for maximum stealth.

**Layering model:**
```
┌─────────────────────────────────┐
│  GRÍMA (this skill)             │  ← Behavioral: timing, typos, paths, pauses
├─────────────────────────────────┤
│  CAPTCHA-NINJA                  │  ← Challenge-solving: sliders, image puzzles
├─────────────────────────────────┤
│  BROWSER-AUTOMATION             │  ← Interaction: navigate, click, type, snapshot
├─────────────────────────────────┤
│  CAMOFOX-BROWSER                │  ← Fingerprint: which browser, anti-detect
└─────────────────────────────────┘
```

---

## 9. Implementation Priority

### Phase 1: Core (SKILL.md + timing.py + cursor_path.py)
- SKILL.md with all behavioral primitives and JS injection scripts
- `scripts/timing.py` with all distribution functions
- `scripts/cursor_path.py` with Bézier path generation
- Platform profiles for top 5 most-encountered platforms

### Phase 2: Intelligence (fingerprint_noise.py + detection-methods.md)
- `scripts/fingerprint_noise.py` for browser fingerprint randomization
- `references/detection-methods.md` cataloging known detection techniques
- `references/impassable-walls.md` fully populated

### Phase 3: Integration (cross-skill delegation)
- Update captcha-ninja SKILL.md to reference Gríma for behavioral timing
- Update browser-automation SKILL.md to reference Gríma for interaction patterns
- Create integration examples showing all four layers composed

---

## 10. Naming and Cultural Notes

**Gríma** (Old Norse: "mask, visor, helmet") — the thing that conceals identity. In Norse mythology, Gríma is not the deceitful counselor (that's Grímr/Gríma Wormtongue, a different figure) — it is the *mask itself*, the protective covering that allows the warrior beneath to move unseen.

The six Norse principles (Erta, Andandi, Óreglulega, Slóð, Rangt-Þá-Rétt, Hugsa) are named in Old Norse to connect them to the Mythic Engineering tradition established in other skills. They serve as memorable mnemonics for the behaviors they represent.

**Vörðr** (Old Norse: "guardian, watcher") is the seventh principle — the one that watches for detection systems and adapts behavior accordingly. It's the meta-principle that makes Gríma situationally aware.