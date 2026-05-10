# Gríma v2.0 — The Mask That Breathes

> *"A mask is not a lie — it is a story told in a different voice."*

Human-mimicry behavioral layer for browser automation. Gríma generates
timing, cursor movement, and fingerprint noise that make automated browsers
indistinguishable from real humans.

## The Six Norse Principles

| Principle | Norse | Meaning |
|---|---|---|
| Right-skewed timing | Erta | Keystroke intervals follow log-normal distributions |
| Wrong-then-right typos | Rangt-Þá-Rétt | Inject then correct realistic typos |
| Mental pause | Hugsa | Proofreading, punctuation, and reading pauses |
| Wandering path | Slóð | Bézier cursor paths with overshoot |
| Breath between actions | Andandi | Inter-field delays, fatigue, page-load pauses |
| Look human | Vörðr | Fingerprint noise for viewport, fonts, WebGL, timezone |

## Installation

```bash
pip install -e .
```

## Quick Start

```python
from scripts.timing import (
    lognormal_keystroke, keystroke_sequence, inject_typos,
    proofreading_pause, form_transition_delay, pre_submit_review,
)
from scripts.cursor_path import (
    generate_bezier_path, generate_click_sequence,
    generate_scroll_path, generate_drag_path,
)
from scripts.fingerprint_noise import (
    generate_viewport_offset, generate_timezone_offset,
    generate_font_list, generate_webgl_noise,
    generate_navigator_overrides, generate_stealth_config,
)

# Keystroke timing
delays = keystroke_sequence("user@example.com")

# Typo injection (protected chars like .@_ are never typoed)
actions = inject_typos("user@example.com", error_rate=0.04)

# Cursor paths
path = generate_bezier_path((0, 0), (500, 300))
clicks = generate_click_sequence((0, 0), (400, 300))

# Fingerprint noise
config = generate_stealth_config(platform="Win32", language="en-US")
```

## API Reference

### timing.py

- **`lognormal_keystroke(median=0.08, sigma=0.4, min_ms=30, max_ms=300)`** → `float`
  — Single keystroke delay in seconds from a log-normal distribution.

- **`should_typo(char, error_rate=0.04, protected_chars=".@_")`** → `bool`
  — Whether to inject a typo for the given character.

- **`keystroke_sequence(text, median=0.08, sigma=0.4, ...)`** → `List[float]`
  — Inter-keystroke delays for typing an entire string.

- **`inject_typos(text, error_rate=0.04, ...)`** → `List[Tuple[str, bool, float]]`
  — Per-character actions with typo and correction delay info.

- **`proofreading_pause(field_type="short_text", custom_range=None)`** → `float`
  — Pause duration after filling a field (reading back).

- **`form_transition_delay(field_index, total_fields, method="random")`** → `Tuple[float, str]`
  — Delay and method (tab/click) between form fields.

- **`pre_submit_review(form_length=5, is_important=False)`** → `float`
  — Pause before form submission, scales with field count.

- **`page_load_pause(expected_complexity="medium")`** → `float`
  — Pause after page load, based on complexity.

- **`scroll_reading_pause(content_length="medium", ...)`** → `List[Tuple[float, float]]`
  — Scroll-then-pause durations for content reading.

### cursor_path.py

- **`generate_bezier_path(start, end, steps=0, ...)`** → `List[Tuple[float, float]]`
  — Bézier curve waypoints with jitter and optional overshoot.

- **`generate_click_sequence(start, target, target_size=(100,40), hover_first=True)`** → `List[Tuple[float, float, float]]`
  — Move → hover → click waypoint sequence with delays.

- **`generate_scroll_path(total_distance=500, direction="down", ...)`** → `List[Tuple[float, float]]`
  — Irregular scroll burst deltas with pauses.

- **`generate_drag_path(start, end, duration=2.5)`** → `List[Tuple[float, float, float]]`
  — Slider drag path with acceleration, overshoot, and micro-pauses.

### fingerprint_noise.py

- **`generate_viewport_offset(base_width=1920, base_height=1080)`** → `Tuple[int, int]`
  — Realistic viewport dimensions close to the requested size.

- **`generate_timezone_offset(real_offset=None, fuzz_range=0)`** → `Dict`
  — Timezone parameters (timezoneId, utcOffset, locale).

- **`generate_font_list(os_type="linux")`** → `List[str]`
  — OS-appropriate font list for fingerprint noise.

- **`generate_webgl_noise(vendor=None, renderer=None, gpu_class=None)`** → `Dict[str, str]`
  — Realistic WebGL vendor/renderer pairs.

- **`generate_navigator_overrides(platform="Win32", language="en-US")`** → `Dict`
  — Complete navigator.* property overrides.

- **`generate_stealth_config(platform="Win32", language="en-US", gpu_class=None)`** → `Dict`
  — Full stealth configuration combining all fingerprint generators.

## Contributing

MIT-licensed. Follow the Mythic Engineering method:

1. Every function is a named principle (Norse kennings)
2. All timing follows empirical distributions, never uniform
3. No real personal data in code, tests, or docs
4. Graceful degradation on invalid input

## License

MIT — see [LICENSE](LICENSE).