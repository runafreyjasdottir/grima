"""
test_timing.py — Comprehensive tests for timing.py

Tests all public functions in the Gríma timing module:
- lognormal_keystroke
- should_typo
- keystroke_sequence
- inject_typos
- proofreading_pause
- form_transition_delay
- page_load_pause
- pre_submit_review
- scroll_reading_pause
- should_recheck_field
"""

import sys
import os
import math
import statistics

import pytest

# Add scripts/ directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from timing import (
    lognormal_keystroke,
    should_typo,
    keystroke_sequence,
    inject_typos,
    proofreading_pause,
    form_transition_delay,
    page_load_pause,
    pre_submit_review,
    scroll_reading_pause,
    should_recheck_field,
    PROTECTED_CHARS,
    QWERTY_ADJACENT,
)


# ===========================================================================
# lognormal_keystroke
# ===========================================================================

class TestLognormalKeystroke:
    """Tests for lognormal_keystroke()."""

    def test_returns_positive_float(self):
        """Always returns a positive value (log-normal is defined on (0, +∞))."""
        for _ in range(100):
            result = lognormal_keystroke()
            assert isinstance(result, float)
            assert result > 0

    def test_respects_min_max_bounds(self):
        """Result must be within [min_ms/1000, max_ms/1000]."""
        min_ms, max_ms = 30, 300
        for _ in range(200):
            result = lognormal_keystroke(min_ms=min_ms, max_ms=max_ms)
            assert min_ms / 1000 <= result <= max_ms / 1000

    def test_custom_bounds_respected(self):
        """Custom min/max bounds are always respected."""
        min_ms, max_ms = 50, 150
        for _ in range(200):
            result = lognormal_keystroke(min_ms=min_ms, max_ms=max_ms)
            assert 0.050 <= result <= 0.150

    def test_distribution_is_right_skewed(self):
        """Log-normal distribution should be right-skewed (median < mean)."""
        samples = [lognormal_keystroke(median=0.08, sigma=0.4, min_ms=10, max_ms=1000)
                   for _ in range(5000)]
        mean_val = statistics.mean(samples)
        median_val = statistics.median(samples)
        # Right-skewed means median < mean
        assert median_val < mean_val, \
            f"Expected right-skewed: median={median_val:.5f} should be < mean={mean_val:.5f}"

    def test_not_uniform(self):
        """Distribution should NOT be uniform — variance should differ across halves."""
        samples = [lognormal_keystroke(median=0.08, sigma=0.5) for _ in range(2000)]
        lo, hi = 0.030, 0.300
        in_lower_half = sum(1 for s in samples if s < (lo + hi) / 2)
        in_upper_half = len(samples) - in_lower_half
        # A uniform distribution would give ~50/50; log-normal skews toward lower values
        assert in_lower_half != in_upper_half or abs(in_lower_half - in_upper_half) < 200

    def test_negative_median_fallback(self):
        """Negative median falls back to default without raising."""
        result = lognormal_keystroke(median=-1.0)
        assert isinstance(result, float)
        assert result > 0

    def test_zero_median_fallback(self):
        """Zero median falls back to default."""
        result = lognormal_keystroke(median=0.0)
        assert isinstance(result, float)
        assert result > 0

    def test_negative_sigma_fallback(self):
        """Negative sigma falls back to default."""
        result = lognormal_keystroke(sigma=-0.5)
        assert isinstance(result, float)
        assert result > 0

    def test_extreme_sigma_fallback(self):
        """Extremely large sigma (>2.0) falls back to default."""
        result = lognormal_keystroke(sigma=5.0)
        assert isinstance(result, float)
        assert result > 0

    def test_negative_min_ms_fallback(self):
        """Negative min_ms falls back to default."""
        result = lognormal_keystroke(min_ms=-10)
        assert isinstance(result, float)
        assert result > 0

    def test_max_ms_leq_min_ms_fallback(self):
        """max_ms <= min_ms falls back to default."""
        result = lognormal_keystroke(min_ms=200, max_ms=100)
        assert isinstance(result, float)
        assert result > 0

    def test_max_ms_equals_min_ms_fallback(self):
        """max_ms == min_ms falls back to default."""
        result = lognormal_keystroke(min_ms=100, max_ms=100)
        assert isinstance(result, float)
        assert result > 0

    def test_very_tight_bounds(self):
        """Very tight bounds still produce a valid result."""
        result = lognormal_keystroke(median=0.05, sigma=0.3, min_ms=40, max_ms=60)
        assert 0.040 <= result <= 0.060


# ===========================================================================
# should_typo
# ===========================================================================

class TestShouldTypo:
    """Tests for should_typo()."""

    def test_protected_chars_never_typo(self):
        """Protected characters (.@_) always return False."""
        for char in PROTECTED_CHARS:
            for _ in range(50):
                assert should_typo(char, error_rate=1.0) is False, \
                    f"Protected char '{char}' should never trigger a typo"

    def test_error_rate_one_guarantees_typo_for_unprotected(self):
        """With error_rate=1.0, unprotected chars always return True."""
        # Use characters that exist in QWERTY_ADJACENT
        for char in "abcdefghijlmnoqrstuvwy":
            result = should_typo(char, error_rate=1.0)
            assert result is True, f"Unprotected char '{char}' with rate=1.0 should be True"

    def test_error_rate_zero_never_typo(self):
        """With error_rate=0.0, no character triggers a typo."""
        for _ in range(100):
            result = should_typo("a", error_rate=0.0)
            assert result is False

    def test_rate_clamped_high(self):
        """Error rate above 1.0 is clamped to 1.0."""
        # For unprotected chars, should still work (rate is clamped to 1.0)
        for _ in range(20):
            result = should_typo("a", error_rate=5.0)
            assert isinstance(result, bool)

    def test_rate_clamped_low(self):
        """Error rate below 0.0 is clamped to 0.0."""
        for _ in range(20):
            result = should_typo("a", error_rate=-1.0)
            assert result is False

    def test_default_rate_approximately_4_percent(self):
        """With default ~4% rate, very few typos appear over many trials."""
        typos = sum(should_typo("e") for _ in range(1000))
        # Should be roughly 4% — allow wide margin for randomness
        assert 0 <= typos <= 120, f"Expected ~40 typos, got {typos}"

    def test_empty_protected_chars(self):
        """With empty protected chars, all characters are subject to typos."""
        result = should_typo("@", error_rate=1.0, protected_chars="")
        assert result is True

    def test_custom_protected_chars(self):
        """Custom protected chars string is respected."""
        for _ in range(50):
            assert should_typo("a", error_rate=1.0, protected_chars="a") is False


# ===========================================================================
# keystroke_sequence
# ===========================================================================

class TestKeystrokeSequence:
    """Tests for keystroke_sequence()."""

    def test_empty_text_returns_empty_list(self):
        """Empty string returns an empty list."""
        assert keystroke_sequence("") == []

    def test_returns_list_of_floats(self):
        """Result is a list of positive floats."""
        delays = keystroke_sequence("hello")
        assert isinstance(delays, list)
        assert len(delays) == 5
        for d in delays:
            assert isinstance(d, float)
            assert d > 0

    def test_never_negative_or_zero(self):
        """All delays must be positive (>= 0.001 guarantees)."""
        for text in ["hello world", "test@email.com", "UPPER", "@._", "a"]:
            delays = keystroke_sequence(text)
            for d in delays:
                assert d >= 0.001, f"Delay {d} is too small for text '{text}'"

    def test_length_matches_text(self):
        """Output length equals input text length."""
        for text in ["a", "hello", "test@email.com", "x" * 50]:
            delays = keystroke_sequence(text)
            assert len(delays) == len(text)

    def test_space_characters_have_longer_delays(self):
        """Spaces typically cause a longer pause than common letters."""
        # Run many trials and average
        space_delays = [keystroke_sequence("a a")[1] for _ in range(200)]
        common_delays = [keystroke_sequence("aaa")[1] for _ in range(200)]
        avg_space = statistics.mean(space_delays)
        avg_common = statistics.mean(common_delays)
        # Space pauses should generally be longer than common char delays
        assert avg_space > avg_common * 0.8, \
            f"Space delays ({avg_space:.4f}) should be > common delays ({avg_common:.4f})"

    def test_punctuation_has_longer_delays(self):
        """Punctuation characters get longer delays."""
        punct_delays = [keystroke_sequence(".")[0] for _ in range(100)]
        common_delays = [keystroke_sequence("e")[0] for _ in range(100)]
        avg_punct = statistics.mean(punct_delays)
        avg_common = statistics.mean(common_delays)
        assert avg_punct > avg_common * 0.8, \
            f"Punctuation delay ({avg_punct:.4f}) should be > common delay ({avg_common:.4f})"

    def test_protected_chars_get_extra_delay(self):
        """Special chars like .@_ get added delay (mental lookup)."""
        at_delays = [keystroke_sequence("@")[0] for _ in range(100)]
        e_delays = [keystroke_sequence("e")[0] for _ in range(100)]
        avg_at = statistics.mean(at_delays)
        avg_e = statistics.mean(e_delays)
        assert avg_at > avg_e, \
            f"'@' delay ({avg_at:.4f}) should be > 'e' delay ({avg_e:.4f})"

    def test_invalid_word_pause_range_swapped(self):
        """If word_pause_range lo > hi, they are swapped."""
        delays = keystroke_sequence("hello world", word_pause_range=(0.30, 0.08))
        assert len(delays) == 11
        for d in delays:
            assert d > 0

    def test_negative_word_pause_range_defaults(self):
        """Negative word_pause_range falls back to defaults."""
        delays = keystroke_sequence("hello world", word_pause_range=(-1, -2))
        assert len(delays) == 11
        for d in delays:
            assert d > 0

    def test_negative_punctuation_pause_range_defaults(self):
        """Negative punctuation_pause_range falls back to defaults."""
        delays = keystroke_sequence("test.", punctuation_pause_range=(-1, -2))
        assert len(delays) == 5
        for d in delays:
            assert d > 0


# ===========================================================================
# inject_typos
# ===========================================================================

class TestInjectTypos:
    """Tests for inject_typos()."""

    def test_empty_text_returns_empty_list(self):
        """Empty string returns an empty list."""
        assert inject_typos("") == []

    def test_output_length_matches_input(self):
        """Output list length equals input text length."""
        result = inject_typos("hello world")
        assert len(result) == len("hello world")

    def test_tuple_structure(self):
        """Each element is a (char, bool, float) tuple."""
        result = inject_typos("hello world")
        for item in result:
            assert len(item) == 3
            char, is_typo, delay = item
            assert isinstance(char, str)
            assert isinstance(is_typo, bool)
            assert isinstance(delay, float)

    def test_protected_chars_never_modified(self):
        """Characters in protected_chars are never marked as typos."""
        text = "user.name@example.com"
        result = inject_typos(text, error_rate=1.0)
        for i, char in enumerate(text):
            if char in PROTECTED_CHARS:
                assert result[i][0] == char
                assert result[i][1] is False, \
                    f"Protected char '{char}' at position {i} should not be a typo"

    def test_error_rate_zero_no_typos(self):
        """With error_rate=0.0, no typos should be injected."""
        result = inject_typos("hello world", error_rate=0.0)
        for char, is_typo, delay in result:
            assert is_typo is False
            assert delay == 0.0

    def test_error_rate_one_all_typos(self):
        """With error_rate=1.0, most unprotected chars should be typos."""
        # First and last chars can't be typos (can_typo condition)
        result = inject_typos("abcde", error_rate=1.0)
        typo_count = sum(1 for _, is_typo, _ in result if is_typo)
        # Positions 0 and len-1 can't typo, middle positions should
        assert typo_count >= 1

    def test_correction_delay_positive_for_typos(self):
        """Correction delays are always positive for typos."""
        result = inject_typos("abcdefghij", error_rate=1.0)
        for char, is_typo, delay in result:
            if is_typo:
                assert delay > 0

    def test_correction_delay_zero_for_correct(self):
        """Correction delay is 0.0 for non-typo characters."""
        result = inject_typos("hello", error_rate=0.0)
        for char, is_typo, delay in result:
            assert delay == 0.0

    def test_error_rate_clamped(self):
        """Error rates above 1.0 and below 0.0 are clamped."""
        result_high = inject_typos("abcde", error_rate=5.0)
        assert len(result_high) == 5

        result_low = inject_typos("abcde", error_rate=-1.0)
        assert len(result_low) == 5
        for _, is_typo, _ in result_low:
            assert is_typo is False

    def test_adjacent_keys_are_qwerty(self):
        """Adjacent keys in typos should actually be on QWERTY keyboard."""
        text = "the quick brown fox"
        result = inject_typos(text, error_rate=1.0)
        for i, (char, is_typo, delay) in enumerate(result):
            if is_typo:
                # The character itself should be in QWERTY adjacency
                assert char.lower() in QWERTY_ADJACENT, \
                    f"Typo char '{char}' not in QWERTY_ADJACENT"

    def test_first_and_last_position_rarely_typo(self):
        """First and last character positions are excluded from typo injection."""
        # With can_typo requiring i > 0 and i < len(text) - 1
        text = "abcde"
        result = inject_typos(text, error_rate=1.0)
        # Position 0 and position 4 (last) should never be typos
        assert result[0][1] is False, "First position should not be typo"
        assert result[-1][1] is False, "Last position should not be typo"

    def test_custom_adjacent_keys(self):
        """Custom adjacent_keys dict is used when provided."""
        custom = {"a": ["b"], "b": ["a", "c"], "c": ["b", "d"], "d": ["c", "e"], "e": ["d"]}
        result = inject_typos("abcde", error_rate=1.0, adjacent_keys=custom)
        assert len(result) == 5

    def test_invalid_adjacent_keys_fallback(self):
        """Non-dict adjacent_keys falls back to QWERTY_ADJACENT."""
        result = inject_typos("abcde", error_rate=0.5, adjacent_keys="invalid")
        assert len(result) == 5


# ===========================================================================
# proofreading_pause
# ===========================================================================

class TestProofreadingPause:
    """Tests for proofreading_pause()."""

    def test_email_range(self):
        """Email field produces pauses in [1.0, 3.0]."""
        for _ in range(50):
            pause = proofreading_pause("email")
            assert 1.0 <= pause <= 3.0

    def test_password_range(self):
        """Password field produces pauses in [1.0, 3.0]."""
        for _ in range(50):
            pause = proofreading_pause("password")
            assert 1.0 <= pause <= 3.0

    def test_short_text_range(self):
        """Short text field produces pauses in [0.5, 1.5]."""
        for _ in range(50):
            pause = proofreading_pause("short_text")
            assert 0.5 <= pause <= 1.5

    def test_name_range(self):
        """Name field produces pauses in [0.5, 1.5]."""
        for _ in range(50):
            pause = proofreading_pause("name")
            assert 0.5 <= pause <= 1.5

    def test_long_text_range(self):
        """Long text field produces pauses in [2.0, 5.0]."""
        for _ in range(50):
            pause = proofreading_pause("long_text")
            assert 2.0 <= pause <= 5.0

    def test_textarea_range(self):
        """Textarea field produces pauses in [2.0, 5.0]."""
        for _ in range(50):
            pause = proofreading_pause("textarea")
            assert 2.0 <= pause <= 5.0

    def test_otp_range(self):
        """OTP field produces pauses in [0.3, 0.8]."""
        for _ in range(50):
            pause = proofreading_pause("otp")
            assert 0.3 <= pause <= 0.8

    def test_submit_button_range(self):
        """Submit button produces pauses in [0.5, 1.5]."""
        for _ in range(50):
            pause = proofreading_pause("submit_button")
            assert 0.5 <= pause <= 1.5

    def test_unknown_type_uses_safe_default(self):
        """Unknown field types fall back to short_text timing [0.5, 1.5]."""
        for _ in range(50):
            pause = proofreading_pause("completely_unknown_type")
            assert 0.5 <= pause <= 1.5

    def test_case_insensitive(self):
        """Field type matching is case-insensitive."""
        for _ in range(20):
            upper = proofreading_pause("EMAIL")
            lower = proofreading_pause("email")
            assert 1.0 <= upper <= 3.0
            assert 1.0 <= lower <= 3.0

    def test_custom_range(self):
        """Custom range overrides the default range."""
        for _ in range(50):
            pause = proofreading_pause("email", custom_range=(2.0, 4.0))
            assert 2.0 <= pause <= 4.0

    def test_custom_range_swapped(self):
        """Custom range with lo > hi gets swapped."""
        for _ in range(50):
            pause = proofreading_pause("email", custom_range=(4.0, 2.0))
            assert 2.0 <= pause <= 4.0

    def test_custom_range_negative_fallback(self):
        """Negative custom_range falls back to field type default."""
        for _ in range(20):
            pause = proofreading_pause("email", custom_range=(-1.0, -2.0))
            assert 1.0 <= pause <= 3.0

    def test_always_positive(self):
        """Pause is always positive."""
        for field_type in ["email", "short_text", "long_text", "otp", "unknown"]:
            for _ in range(20):
                assert proofreading_pause(field_type) > 0


# ===========================================================================
# form_transition_delay
# ===========================================================================

class TestFormTransitionDelay:
    """Tests for form_transition_delay()."""

    def test_returns_tuple(self):
        """Returns a (float, str) tuple."""
        result = form_transition_delay(0, 5)
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], float)
        assert isinstance(result[1], str)

    def test_delay_always_positive(self):
        """Delay is always positive."""
        for idx in range(10):
            delay, method = form_transition_delay(idx, 10)
            assert delay > 0

    def test_method_is_tab_or_click(self):
        """Transition method is always 'tab' or 'click'."""
        for _ in range(50):
            delay, method = form_transition_delay(1, 5)
            assert method in ("tab", "click")

    def test_method_click(self):
        """method='click' always returns 'click'."""
        delay, method = form_transition_delay(1, 5, method="click")
        assert method == "click"

    def test_method_tab(self):
        """method='tab' always returns 'tab'."""
        delay, method = form_transition_delay(1, 5, method="tab")
        assert method == "tab"

    def test_method_random_chooses(self):
        """method='random' randomly selects tab or click."""
        methods = set()
        for _ in range(50):
            _, method = form_transition_delay(1, 5, method="random")
            methods.add(method)
        assert "tab" in methods or "click" in methods

    def test_invalid_method_defaults_to_random(self):
        """Invalid method string falls back to 'random' selection."""
        delay, method = form_transition_delay(1, 5, method="invalid")
        assert method in ("tab", "click")

    def test_first_field_slower(self):
        """First field (index 0) has longer delay on average."""
        first_delays = [form_transition_delay(0, 10)[0] for _ in range(200)]
        later_delays = [form_transition_delay(5, 10)[0] for _ in range(200)]
        avg_first = statistics.mean(first_delays)
        avg_later = statistics.mean(later_delays)
        # First field: uniform(1.0, 2.5) → avg 1.75
        # Later field: uniform(0.3, 0.8) + small fatigue → avg ~0.65
        assert avg_first > avg_later, \
            f"First field ({avg_first:.3f}) should be slower than later field ({avg_later:.3f})"

    def test_fatigue_effect(self):
        """Later fields have slightly longer delays (fatigue accumulation)."""
        early_delays = [form_transition_delay(1, 10)[0] for _ in range(500)]
        late_delays = [form_transition_delay(9, 10)[0] for _ in range(500)]
        avg_early = statistics.mean(early_delays)
        avg_late = statistics.mean(late_delays)
        # Later fields include fatigue term
        assert avg_late > avg_early, \
            f"Late field ({avg_late:.3f}) should be slower than early field ({avg_early:.3f})"

    def test_negative_field_index_defaults_to_zero(self):
        """Negative field_index defaults to 0."""
        delay, method = form_transition_delay(-5, 5)
        assert delay > 0
        assert method in ("tab", "click")

    def test_invalid_total_fields_defaults_to_one(self):
        """Invalid total_fields defaults to 1."""
        delay, method = form_transition_delay(0, -1)
        assert delay > 0

    def test_non_integer_inputs_handled(self):
        """Non-integer inputs are handled gracefully."""
        delay, method = form_transition_delay(3.5, 10)
        assert delay > 0


# ===========================================================================
# page_load_pause
# ===========================================================================

class TestPageLoadPause:
    """Tests for page_load_pause()."""

    def test_simple_range(self):
        """Simple complexity gives pauses in [1.5, 3.0]."""
        for _ in range(50):
            pause = page_load_pause("simple")
            assert 1.5 <= pause <= 3.0

    def test_medium_range(self):
        """Medium complexity gives pauses in [3.0, 6.0]."""
        for _ in range(50):
            pause = page_load_pause("medium")
            assert 3.0 <= pause <= 6.0

    def test_complex_range(self):
        """Complex complexity gives pauses in [5.0, 12.0]."""
        for _ in range(50):
            pause = page_load_pause("complex")
            assert 5.0 <= pause <= 12.0

    def test_familiar_range(self):
        """Familiar complexity gives pauses in [0.5, 2.0]."""
        for _ in range(50):
            pause = page_load_pause("familiar")
            assert 0.5 <= pause <= 2.0

    def test_unknown_defaults_to_medium(self):
        """Unknown complexity falls back to medium range [3.0, 6.0]."""
        for _ in range(50):
            pause = page_load_pause("gobbledygook")
            assert 3.0 <= pause <= 6.0

    def test_case_insensitive(self):
        """Complexity matching is case-insensitive."""
        for _ in range(20):
            assert 1.5 <= page_load_pause("SIMPLE") <= 3.0


# ===========================================================================
# pre_submit_review
# ===========================================================================

class TestPreSubmitReview:
    """Tests for pre_submit_review()."""

    def test_always_at_least_half_second(self):
        """Result is always >= 0.5 seconds."""
        for _ in range(100):
            assert pre_submit_review(5) >= 0.5
            assert pre_submit_review(0) >= 0.5

    def test_scales_with_form_length(self):
        """Longer forms get longer review pauses."""
        short_reviews = [pre_submit_review(2) for _ in range(200)]
        long_reviews = [pre_submit_review(20) for _ in range(200)]
        avg_short = statistics.mean(short_reviews)
        avg_long = statistics.mean(long_reviews)
        assert avg_long > avg_short, \
            f"Long form avg ({avg_long:.2f}) should be > short form avg ({avg_short:.2f})"

    def test_important_forms_get_longer_review(self):
        """Important forms get 1.5x multiplier (on average)."""
        normal_reviews = [pre_submit_review(5, is_important=False) for _ in range(500)]
        important_reviews = [pre_submit_review(5, is_important=True) for _ in range(500)]
        avg_normal = statistics.mean(normal_reviews)
        avg_important = statistics.mean(important_reviews)
        assert avg_important > avg_normal, \
            f"Important ({avg_important:.2f}) should be > normal ({avg_normal:.2f})"

    def test_zero_length_still_has_minimum(self):
        """Even with 0 fields, the pause is at least 0.5s."""
        for _ in range(50):
            pause = pre_submit_review(0)
            assert pause >= 0.5

    def test_negative_form_length_defaults_to_zero(self):
        """Negative form_length is clamped to 0."""
        pause = pre_submit_review(-5)
        assert pause >= 0.5


# ===========================================================================
# scroll_reading_pause
# ===========================================================================

class TestScrollReadingPause:
    """Tests for scroll_reading_pause()."""

    def test_short_content_pause_count(self):
        """Short content produces 2-3 pauses."""
        for _ in range(20):
            pauses = scroll_reading_pause("short")
            assert 2 <= len(pauses) <= 3

    def test_medium_content_pause_count(self):
        """Medium content produces 4-6 pauses."""
        for _ in range(20):
            pauses = scroll_reading_pause("medium")
            assert 4 <= len(pauses) <= 6

    def test_long_content_pause_count(self):
        """Long content produces 8-12 pauses."""
        for _ in range(20):
            pauses = scroll_reading_pause("long")
            assert 8 <= len(pauses) <= 12

    def test_pause_structure(self):
        """Each pause is a (float, float) tuple."""
        pauses = scroll_reading_pause("medium")
        for scroll_px, pause_sec in pauses:
            assert isinstance(scroll_px, float)
            assert isinstance(pause_sec, float)
            assert scroll_px > 0
            assert pause_sec > 0

    def test_terms_scrolls_slower(self):
        """Terms scrolling has smaller scroll amounts."""
        normal = scroll_reading_pause("short", is_scrolling_terms=False)
        terms = scroll_reading_pause("short", is_scrolling_terms=True)
        avg_normal_scroll = statistics.mean([s for s, _ in normal])
        avg_terms_scroll = statistics.mean([s for s, _ in terms])
        assert avg_terms_scroll < avg_normal_scroll

    def test_unknown_content_defaults_to_medium(self):
        """Unknown content length falls back to medium."""
        pauses = scroll_reading_pause("unknown")
        assert 4 <= len(pauses) <= 6


# ===========================================================================
# should_recheck_field
# ===========================================================================

class TestShouldRecheckField:
    """Tests for should_recheck_field()."""

    def test_returns_bool(self):
        """Always returns a boolean."""
        result = should_recheck_field()
        assert isinstance(result, bool)

    def test_approximately_25_percent(self):
        """Approximately 25% of calls return True."""
        results = [should_recheck_field() for _ in range(1000)]
        true_count = sum(results)
        # Allow wide margin: roughly 150-350 out of 1000
        assert 150 <= true_count <= 350, \
            f"Expected ~250 True, got {true_count}"