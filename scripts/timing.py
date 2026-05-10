"""
timing.py — Human-mimicry timing distributions for browser automation.

Generated timings follow empirically-grounded distributions, NOT uniform random ranges.
Real keystroke intervals are right-skewed; most are fast, some are slow.

All timings in seconds unless noted.

Privacy audit: No real emails, usernames, API keys, tokens, or internal
infrastructure references present. All example data uses example.com domain.
"""

import random
import math
import logging
from typing import Dict, List, Tuple, Optional, Union

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# QWERTY adjacency map for typo generation
QWERTY_ADJACENT: Dict[str, List[str]] = {
    'a': ['q', 's', 'z'], 'b': ['v', 'g', 'h', 'n'],
    'c': ['x', 'd', 'f', 'v'], 'd': ['s', 'e', 'r', 'f', 'c', 'x'],
    'e': ['w', 'r', 'd', 's', '3'], 'f': ['d', 'r', 't', 'g', 'v', 'c'],
    'g': ['f', 't', 'y', 'h', 'b', 'v'], 'h': ['g', 'y', 'u', 'j', 'n', 'b'],
    'i': ['u', '8', '9', 'k', 'o'], 'j': ['h', 'u', 'i', 'k', 'm', 'n'],
    'k': ['j', 'i', 'o', 'l', ',', 'm'], 'l': ['k', 'o', 'p', ';', '.'],
    'm': ['n', 'j', 'k', ','], 'n': ['b', 'h', 'j', 'm'],
    'o': ['i', '9', 'p', 'l'], 'p': ['o', '0', '[', ';', 'l'],
    'q': ['1', 'w', 'a', 's'], 'r': ['e', '4', 't', 'f', 'd'],
    's': ['a', 'w', 'e', 'd', 'x', 'z'], 't': ['r', '5', 'y', 'g', 'f'],
    'u': ['y', '7', 'i', 'j', 'h'], 'v': ['c', 'f', 'g', 'b'],
    'w': ['q', '2', 'e', 's', 'a'], 'x': ['z', 's', 'd', 'c'],
    'y': ['t', '6', 'u', 'h', 'g'], 'z': ['a', 's', 'x'],
    '1': ['2', 'q'], '2': ['1', '3', 'w', 'q'],
    '3': ['2', '4', 'e', 'w'], '4': ['3', '5', 'r', 'e'],
    '5': ['4', '6', 't', 'r'], '6': ['5', '7', 'y', 't'],
    '7': ['6', '8', 'u', 'y'], '8': ['7', '9', 'i', 'u'],
    '9': ['8', '0', 'o', 'i'], '0': ['9', '-', 'p', 'o'],
}

# Characters that should never be typoed (email-critical, structural)
PROTECTED_CHARS: str = '.@_'

# Safe defaults for lognormal_keystroke
_DEFAULT_MEDIAN: float = 0.08
_DEFAULT_SIGMA: float = 0.4
_DEFAULT_MIN_MS: int = 30
_DEFAULT_MAX_MS: int = 300


# ---------------------------------------------------------------------------
# Core timing functions
# ---------------------------------------------------------------------------

def lognormal_keystroke(
    median: float = _DEFAULT_MEDIAN,
    sigma: float = _DEFAULT_SIGMA,
    min_ms: int = _DEFAULT_MIN_MS,
    max_ms: int = _DEFAULT_MAX_MS,
) -> float:
    """
    Generate a single keystroke delay in seconds using a log-normal distribution.

    Uses log-normal distribution (Erta principle):
    - Real keystroke intervals are right-skewed; most are fast, some are slow.
    - The distribution is always right-skewed and by construction never
      returns a negative value (log-normal is defined on (0, +∞)).

    Args:
        median: Geometric mean inter-key delay in seconds.
            Must be positive.  Typical values: 0.06–0.12.
            Falls back to 0.08 if out of range.
        sigma: Shape (spread) parameter for the log-normal.
            Must be positive, reasonable range 0.1–1.0.
            Falls back to 0.4 if out of range.
        min_ms: Minimum delay in milliseconds (clamps low end).
            Falls back to 30 if negative.
        max_ms: Maximum delay in milliseconds (clamps high end).
            Falls back to 300 if less than or equal to min_ms.

    Returns:
        float: Delay in seconds, guaranteed in [min_ms/1000, max_ms/1000]
            and always non-negative.

    Raises:
        Nothing.  Invalid inputs are silently corrected with a warning.

    Examples:
        >>> delay = lognormal_keystroke()
        >>> 0.03 <= delay <= 0.3
        True
        >>> lognormal_keystroke(median=0.10, sigma=0.3)
        0.076...
    """
    # --- Input validation with safe fallbacks ---
    if median <= 0:
        logger.warning("lognormal_keystroke: median=%.4f is not positive, "
                        "falling back to %.4f", median, _DEFAULT_MEDIAN)
        median = _DEFAULT_MEDIAN
    if sigma <= 0 or sigma > 2.0:
        logger.warning("lognormal_keystroke: sigma=%.4f out of reasonable "
                        "range [0.1, 1.0], falling back to %.4f",
                        sigma, _DEFAULT_SIGMA)
        sigma = _DEFAULT_SIGMA
    if min_ms < 0:
        logger.warning("lognormal_keystroke: min_ms=%d is negative, "
                        "falling back to %d", min_ms, _DEFAULT_MIN_MS)
        min_ms = _DEFAULT_MIN_MS
    if max_ms <= min_ms:
        logger.warning("lognormal_keystroke: max_ms=%d must be > min_ms=%d, "
                        "falling back to %d", max_ms, min_ms, _DEFAULT_MAX_MS)
        max_ms = _DEFAULT_MAX_MS

    try:
        mu = math.log(median)
        delay: float = random.lognormvariate(mu, sigma)
    except (ValueError, OverflowError) as exc:
        logger.warning("lognormal_keystroke: distribution error (%s), "
                        "returning safe default", exc)
        return median

    # Clamp to [min_ms/1000, max_ms/1000] — guaranteed non-negative
    lo = min_ms / 1000.0
    hi = max_ms / 1000.0
    delay = max(lo, min(hi, delay))
    return delay


def should_typo(
    char: str,
    error_rate: float = 0.04,
    protected_chars: str = PROTECTED_CHARS,
) -> bool:
    """
    Determine whether a typo should occur for the given character.

    Protected characters (.@_) are never typoed regardless of error_rate,
    because a typo in an email address or delimiter would defeat the purpose
    of realistic automation.

    Args:
        char: Single character to evaluate.
        error_rate: Probability of a typo per character (default 0.04).
            Valid range [0.0, 1.0]; clamped if out of range.
        protected_chars: Characters that should never be typoed.

    Returns:
        bool: True if a typo should be applied, False otherwise.

    Examples:
        >>> should_typo('e')
        False  # ~96% of the time
        >>> should_typo('@')
        False  # Always False — protected
        >>> should_typo('a', error_rate=1.0)
        True   # Unprotected char with 100% rate
    """
    # Validate error_rate
    if not 0.0 <= error_rate <= 1.0:
        logger.warning("should_typo: error_rate=%.4f out of [0,1], clamping",
                        error_rate)
        error_rate = max(0.0, min(1.0, error_rate))

    # Protected characters are never typoed
    if char in protected_chars:
        return False

    return random.random() < error_rate


def keystroke_sequence(
    text: str,
    median: float = 0.08,
    sigma: float = 0.4,
    word_pause_range: Tuple[float, float] = (0.08, 0.25),
    punctuation_pause_range: Tuple[float, float] = (0.15, 0.40),
    special_char_slower: bool = True,
) -> List[float]:
    """
    Generate a sequence of inter-keystroke delays for typing *text*.

    Applies:
    - Log-normal base timing (Erta)
    - Slower timing for special characters like @, _, . (mental lookup)
    - Word-boundary pauses (Andandi — breath between words)
    - Punctuation pauses (Hugsa — mental pause for punctuation)

    Args:
        text: The text to generate timings for.  Empty string returns [].
        median: Base median inter-key delay in seconds.
            Validated by ``lognormal_keystroke``.
        sigma: Log-normal shape parameter.
            Validated by ``lognormal_keystroke``.
        word_pause_range: (min, max) pause after spaces in seconds.
            Swapped if min > max; defaults to (0.08, 0.25) if invalid.
        punctuation_pause_range: (min, max) pause after punctuation in seconds.
            Swapped if min > max; defaults to (0.15, 0.40) if invalid.
        special_char_slower: Whether to slow down on special characters.

    Returns:
        List[float]: Delay values in seconds, one per character.
            Always empty for empty input; all values guaranteed non-negative.

    Examples:
        >>> timings = keystroke_sequence("hello")
        >>> len(timings) == 5
        True
    """
    if not text:
        return []

    # Validate pause ranges
    lo_w, hi_w = word_pause_range
    if lo_w < 0 or hi_w < 0:
        logger.warning("keystroke_sequence: negative word_pause_range, "
                        "using default (0.08, 0.25)")
        lo_w, hi_w = 0.08, 0.25
    if lo_w > hi_w:
        lo_w, hi_w = hi_w, lo_w

    lo_p, hi_p = punctuation_pause_range
    if lo_p < 0 or hi_p < 0:
        logger.warning("keystroke_sequence: negative punctuation_pause_range, "
                        "using default (0.15, 0.40)")
        lo_p, hi_p = 0.15, 0.40
    if lo_p > hi_p:
        lo_p, hi_p = hi_p, lo_p

    delays: List[float] = []
    common_chars = set('etaoins hrdlu')

    for char in text:
        base = lognormal_keystroke(median, sigma)

        if special_char_slower and char in PROTECTED_CHARS:
            base += random.uniform(0.10, 0.25)
        elif char.isupper():
            base += random.uniform(0.05, 0.12)  # Shift+key
        elif char in common_chars:
            base *= 0.85  # Common chars typed faster
        elif char == ' ':
            base = random.uniform(lo_w, hi_w)
            base += lognormal_keystroke(median * 0.5, sigma)
        elif char in '.,;:!?':
            base = random.uniform(lo_p, hi_p)

        # Guarantee non-negative result
        delays.append(max(0.001, base))

    return delays


def inject_typos(
    text: str,
    error_rate: float = 0.04,
    protected_chars: str = PROTECTED_CHARS,
    adjacent_keys: Optional[Dict[str, List[str]]] = None,
) -> List[Tuple[str, bool, float]]:
    """
    Inject typos into text following the Rangt-Þá-Rétt (Wrong-then-Right) principle.

    Returns a sequence of actions:
    ``(char, is_typo, correction_delay)`` for each character position.

    Typo types (weighted):
    - 60% adjacent key (e.g., 'e' → 'r')
    - 20% transposition (e.g., 'the' → 'teh')
    - 10% omission-then-insert (e.g., 'acount' → 'account')
    - 10% double-then-delete (e.g., 'succcess' → 'success')

    Protected characters (.@_) are never typoed regardless of error_rate.

    Args:
        text: Original text.  Empty string returns [].
        error_rate: Probability of typo per character (default 4%).
            Clamped to [0.0, 1.0] if out of range.
        protected_chars: Characters that should never be typoed.
        adjacent_keys: QWERTY adjacency map.  Defaults to ``QWERTY_ADJACENT``.

    Returns:
        List[Tuple[str, bool, float]]: Per-character tuples of
            (character, is_typo, correction_delay_seconds).

    Examples:
        >>> actions = inject_typos("hello", error_rate=0.5)
        >>> all(isinstance(a[1], bool) for a in actions)
        True
        >>> inject_typos("a@", protected_chars=".@_")[1][1]  # '@' never typoed
        False
    """
    if not text:
        return []

    # Validate error_rate
    if not 0.0 <= error_rate <= 1.0:
        logger.warning("inject_typos: error_rate=%.4f out of [0,1], clamping",
                        error_rate)
        error_rate = max(0.0, min(1.0, error_rate))

    if adjacent_keys is None:
        adjacent_keys = QWERTY_ADJACENT
    if not isinstance(adjacent_keys, dict):
        logger.warning("inject_typos: adjacent_keys must be a dict, "
                        "using default QWERTY_ADJACENT")
        adjacent_keys = QWERTY_ADJACENT

    result: List[Tuple[str, bool, float]] = []
    i = 0
    while i < len(text):
        char = text[i]
        can_typo = (
            i > 0
            and i < len(text) - 1
            and char not in protected_chars
            and char.lower() in adjacent_keys
        )

        if can_typo and random.random() < error_rate:
            typo_roll = random.random()
            if typo_roll < 0.60:
                # Adjacent key typo
                correction = random.uniform(0.10, 0.35)
            elif typo_roll < 0.80:
                # Transposition
                correction = random.uniform(0.15, 0.30)
            elif typo_roll < 0.90:
                # Omission-then-insert
                correction = random.uniform(0.20, 0.40)
            else:
                # Double-then-delete
                correction = random.uniform(0.10, 0.25)
            result.append((char, True, correction))
        else:
            result.append((char, False, 0.0))

        i += 1

    return result


def proofreading_pause(
    field_type: str = "short_text",
    custom_range: Optional[Tuple[float, float]] = None,
) -> float:
    """
    Generate a proofreading / reading-back pause duration (Hugsa principle).

    Field type determines typical pause:
    - ``"email"`` / ``"password"``: 1.0–3.0 s (verifying correctness)
    - ``"short_text"`` / ``"name"``: 0.5–1.5 s (quick scan)
    - ``"long_text"`` / ``"textarea"``: 2.0–5.0 s (actual proofreading)
    - ``"otp"``: 0.3–0.8 s (quick verify)
    - ``"submit_button"``: 0.5–1.5 s (final hesitation)
    - Any unknown type: falls back to (0.5, 1.5)

    Args:
        field_type: Category of the form field.  Case-insensitive.
            Unknown types fall back to ``"short_text"`` timings.
        custom_range: Override ``(lo, hi)`` in seconds.
            Swapped if lo > hi; rejected if negative (falls back to type default).

    Returns:
        float: Pause duration in seconds, guaranteed in [0.3, 5.5] range
            and always positive.

    Examples:
        >>> p = proofreading_pause("email")
        >>> 1.0 <= p <= 3.0
        True
        >>> proofreading_pause("unknown_type")
        0.8...  # falls back to short_text defaults
    """
    ranges: Dict[str, Tuple[float, float]] = {
        "email": (1.0, 3.0),
        "password": (1.0, 3.0),
        "short_text": (0.5, 1.5),
        "name": (0.5, 1.5),
        "long_text": (2.0, 5.0),
        "textarea": (2.0, 5.0),
        "otp": (0.3, 0.8),
        "submit_button": (0.5, 1.5),
    }

    # Normalise field_type to lowercase
    field_type = field_type.lower() if isinstance(field_type, str) else "short_text"

    if custom_range is not None:
        lo, hi = custom_range
        if lo < 0 or hi < 0:
            logger.warning("proofreading_pause: negative custom_range, "
                            "falling back to type default")
            custom_range = None
        elif lo > hi:
            lo, hi = hi, lo
            custom_range = (lo, hi)

    if custom_range is not None:
        lo, hi = custom_range
    else:
        lo, hi = ranges.get(field_type, ranges["short_text"])

    # Log-normal within range for natural distribution
    try:
        mu = math.log(max((lo + hi) / 2, 0.001))
        sigma = 0.3
        pause = random.lognormvariate(mu, sigma)
    except (ValueError, OverflowError):
        logger.warning("proofreading_pause: distribution error, "
                        "returning midpoint")
        pause = (lo + hi) / 2

    return max(lo, min(hi, pause))


def form_transition_delay(
    field_index: int,
    total_fields: int,
    method: str = "random",
) -> Tuple[float, str]:
    """
    Generate delay between form fields (Andandi — breath between actions).

    Later fields get slightly longer delays (fatigue effect).
    First field gets extra time (finding the form).

    Args:
        field_index: 0-based index of the field about to be filled.
            Must be >= 0; clamped to 0 if negative.
        total_fields: Total number of fields in the form.
            Must be >= 1; clamped to 1 if invalid.
        method: ``"random"`` (randomly choose tab or click),
            ``"click"``, or ``"tab"``.
            Falls back to ``"random"`` for unrecognised values.

    Returns:
        Tuple[float, str]: (delay_seconds, transition_method).

    Examples:
        >>> delay, how = form_transition_delay(0, 5)
        >>> delay > 0
        True
        >>> how in ("tab", "click")
        True
    """
    # Validate field_index
    if not isinstance(field_index, int) or field_index < 0:
        logger.warning("form_transition_delay: field_index=%r invalid, "
                        "defaulting to 0", field_index)
        field_index = 0

    # Validate total_fields
    if not isinstance(total_fields, int) or total_fields < 1:
        logger.warning("form_transition_delay: total_fields=%r invalid, "
                        "defaulting to 1", total_fields)
        total_fields = 1

    # Validate method
    valid_methods = ("random", "click", "tab")
    if method not in valid_methods:
        logger.warning("form_transition_delay: method=%r unrecognised, "
                        "falling back to 'random'", method)
        method = "random"

    if method == "random":
        method = "tab" if random.random() < 0.4 else "click"

    if field_index == 0:
        # Finding the form — longer delay
        delay = random.uniform(1.0, 2.5)
    else:
        # Base transition delay
        base = random.uniform(0.3, 0.8)
        # Fatigue: later fields have slightly longer delays
        fatigue = (field_index / max(total_fields, 1)) * random.uniform(0.1, 0.3)
        delay = base + fatigue

    return (delay, method)


def page_load_pause(expected_complexity: str = "medium") -> float:
    """
    Generate a pause after page load (Andandi — human reading the page).

    Complexity-based timings:
    - ``"simple"``: 1.5–3.0 s (login page, simple form)
    - ``"medium"``: 3.0–6.0 s (dashboard, settings page)
    - ``"complex"``: 5.0–12.0 s (terms of service, long article)
    - ``"familiar"``: 0.5–2.0 s (page the user has seen before)

    Args:
        expected_complexity: One of ``"simple"``, ``"medium"``,
            ``"complex"``, ``"familiar"``.  Case-insensitive.
            Unknown values fall back to ``"medium"``.

    Returns:
        float: Pause duration in seconds, always positive.

    Examples:
        >>> p = page_load_pause("simple")
        >>> 1.5 <= p <= 3.0
        True
    """
    ranges: Dict[str, Tuple[float, float]] = {
        "simple": (1.5, 3.0),
        "medium": (3.0, 6.0),
        "complex": (5.0, 12.0),
        "familiar": (0.5, 2.0),
    }
    key = expected_complexity.lower() if isinstance(expected_complexity, str) else "medium"
    lo, hi = ranges.get(key, ranges["medium"])
    return random.uniform(lo, hi)


def pre_submit_review(
    form_length: int = 5,
    is_important: bool = False,
) -> float:
    """
    Generate pre-submission review pause (Hugsa principle).

    The single biggest anti-detection signal: robots submit instantly,
    humans re-read their form.  Duration scales with form length.

    Args:
        form_length: Number of fields in the form.
            Must be >= 0; clamped to 0 if negative.
        is_important: Whether this is a critical submission
            (signup, payment).

    Returns:
        float: Pause duration in seconds, always >= 0.5.

    Examples:
        >>> p = pre_submit_review(5, is_important=True)
        >>> p > 0.5
        True
    """
    # Validate form_length
    if not isinstance(form_length, int) or form_length < 0:
        logger.warning("pre_submit_review: form_length=%r invalid, "
                        "defaulting to 0", form_length)
        form_length = 0

    base = 1.0 + (form_length * random.uniform(0.4, 0.8))
    if is_important:
        base *= 1.5
    return base + random.uniform(0.5, 2.0)


def scroll_reading_pause(
    content_length: str = "medium",
    is_scrolling_terms: bool = False,
) -> List[Tuple[float, float]]:
    """
    Generate a sequence of scroll-then-pause durations (Hugsa — reading).

    Simulates a human scrolling through content at variable speed
    with natural reading pauses.

    Args:
        content_length: ``"short"`` (2–3 pauses), ``"medium"`` (4–6),
            or ``"long"`` (8–12).  Unknown values fall back to ``"medium"``.
        is_scrolling_terms: If scrolling ToS/agreements
            (slower scrolling, more pauses).

    Returns:
        List[Tuple[float, float]]: Pairs of (scroll_px, pause_seconds).

    Examples:
        >>> pauses = scroll_reading_pause("short")
        >>> 2 <= len(pauses) <= 3
        True
    """
    count_ranges: Dict[str, Tuple[int, int]] = {
        "short": (2, 3), "medium": (4, 6), "long": (8, 12),
    }
    key = content_length.lower() if isinstance(content_length, str) else "medium"
    lo, hi = count_ranges.get(key, count_ranges["medium"])
    count = random.randint(lo, hi)

    pauses: List[Tuple[float, float]] = []
    for _ in range(count):
        scroll_amount = random.randint(150, 450)
        if is_scrolling_terms:
            scroll_amount = int(scroll_amount * 0.6)

        pause_duration = random.uniform(1.0, 3.5)
        if is_scrolling_terms:
            pause_duration = random.uniform(2.0, 5.0)

        pauses.append((float(scroll_amount), pause_duration))

    return pauses


def should_recheck_field() -> bool:
    """
    25% chance of going back to 're-check' a field (human re-reading behavior).

    The user clicks a field, reads it, but doesn't change anything.

    Returns:
        bool: True if a recheck should happen (~25% probability).
    """
    return random.random() < 0.25


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        text = " ".join(sys.argv[1:])
    else:
        text = "user@example.com"

    print(f"Generating timing for: '{text}'")
    print(f"  Keystroke delays: {keystroke_sequence(text)}")

    actions = inject_typos(text)
    has_typos = [a for a in actions if a[1]]
    print(f"  Typos injected: {len(has_typos)} / {len(text)} chars")
    print(f"  Proofreading pause: {proofreading_pause('email'):.2f}s")
    print(f"  Pre-submit review: {pre_submit_review(5, is_important=True):.2f}s")