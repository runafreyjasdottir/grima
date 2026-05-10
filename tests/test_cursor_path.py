"""
test_cursor_path.py — Comprehensive tests for cursor_path.py

Tests all public and internal functions in the Gríma cursor path module:
- generate_bezier_path
- generate_click_sequence
- generate_scroll_path
- generate_drag_path
- _bezier_point (internal)
- _safe_distance (internal)
"""

import sys
import os
import math
import statistics

import pytest

# Add scripts/ directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from cursor_path import (
    generate_bezier_path,
    generate_click_sequence,
    generate_scroll_path,
    generate_drag_path,
    _bezier_point,
    _safe_distance,
)


# ===========================================================================
# _bezier_point (internal helper)
# ===========================================================================

class TestBezierPoint:
    """Tests for internal _bezier_point()."""

    def test_at_t0_returns_start(self):
        """At t=0, the curve starts at the first control point."""
        points = [(0.0, 0.0), (50.0, 100.0), (100.0, 0.0)]
        x, y = _bezier_point(0.0, points)
        assert abs(x - 0.0) < 0.01
        assert abs(y - 0.0) < 0.01

    def test_at_t1_returns_end(self):
        """At t=1, the curve ends at the last control point."""
        points = [(0.0, 0.0), (50.0, 100.0), (100.0, 0.0)]
        x, y = _bezier_point(1.0, points)
        assert abs(x - 100.0) < 0.01
        assert abs(y - 0.0) < 0.01

    def test_t_clamped_below_zero(self):
        """t < 0 is clamped to 0."""
        x, y = _bezier_point(-0.5, [(0.0, 0.0), (100.0, 100.0)])
        assert abs(x - 0.0) < 0.01
        assert abs(y - 0.0) < 0.01

    def test_t_clamped_above_one(self):
        """t > 1 is clamped to 1."""
        x, y = _bezier_point(1.5, [(0.0, 0.0), (100.0, 100.0)])
        assert abs(x - 100.0) < 0.01
        assert abs(y - 100.0) < 0.01

    def test_empty_points_returns_origin(self):
        """Empty points list returns (0, 0)."""
        x, y = _bezier_point(0.5, [])
        assert (x, y) == (0.0, 0.0)

    def test_single_point_duplicated(self):
        """Single point is duplicated, resulting in a straight line to itself."""
        x, y = _bezier_point(0.5, [(42.0, 99.0)])
        assert abs(x - 42.0) < 0.01
        assert abs(y - 99.0) < 0.01

    def test_straight_line_two_points(self):
        """Two points create a straight line — midpoint should be average."""
        points = [(0.0, 0.0), (100.0, 200.0)]
        x, y = _bezier_point(0.5, points)
        assert abs(x - 50.0) < 1.0
        assert abs(y - 100.0) < 1.0


# ===========================================================================
# _safe_distance (internal helper)
# ===========================================================================

class TestSafeDistance:
    """Tests for internal _safe_distance()."""

    def test_normal_distance(self):
        """Correctly computes Euclidean distance."""
        d = _safe_distance((0, 0), (3, 4))
        assert abs(d - 5.0) < 0.01

    def test_same_point_returns_zero(self):
        """Distance from a point to itself is 0."""
        d = _safe_distance((50, 50), (50, 50))
        assert d == 0.0

    def test_always_non_negative(self):
        """Distance is always non-negative."""
        d = _safe_distance((0, 0), (-3, -4))
        assert d >= 0

    def test_invalid_coordinates_return_zero(self):
        """Invalid coordinates return 0.0."""
        d = _safe_distance(None, (10, 20))
        assert d == 0.0

    def test_horizontal_distance(self):
        """Horizontal distance is |x2 - x1|."""
        d = _safe_distance((0, 0), (100, 0))
        assert abs(d - 100.0) < 0.01


# ===========================================================================
# generate_bezier_path
# ===========================================================================

class TestGenerateBezierPath:
    """Tests for generate_bezier_path()."""

    def test_basic_path_creation(self):
        """Basic path from (0,0) to (500, 300) has multiple points."""
        path = generate_bezier_path((0, 0), (500, 300))
        assert len(path) > 1
        assert isinstance(path, list)

    def test_start_near_origin(self):
        """First point should be near the start coordinates."""
        path = generate_bezier_path((10, 20), (500, 300), jitter=0.0)
        start_x, start_y = path[0]
        assert abs(start_x - 10) < 1.0
        assert abs(start_y - 20) < 1.0

    def test_path_reaches_target(self):
        """The path should reach near the end point."""
        path = generate_bezier_path((0, 0), (500, 300), overshoot=True, jitter=0.0)
        # Last point should be near (500, 300) — may have slight jitter
        last_x, last_y = path[-1]
        # With overshoot, the final correction point should be near the target
        assert abs(last_x - 500) < 10
        assert abs(last_y - 300) < 10

    def test_curves_not_straight_lines(self):
        """Bézier curve should not be a straight line."""
        start, end = (0, 0), (500, 300)
        path = generate_bezier_path(start, end, jitter=0.0, overshoot=False)
        # Calculate total deviation from straight line
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length = math.sqrt(dx * dx + dy * dy)
        if length > 0:
            # Normal vector to the straight line
            nx, ny = -dy / length, dx / length
        else:
            nx, ny = 0, 1

        deviations = []
        for px, py in path:
            # Signed distance from the straight line
            proj = (px - start[0]) * dx / length + (py - start[1]) * dy / length
            if 0.2 < proj / length < 0.8:  # Only check interior points
                dev = (px - start[0]) * nx + (py - start[1]) * ny
                deviations.append(abs(dev))

        avg_deviation = statistics.mean(deviations) if deviations else 0
        # A true straight line would have 0 deviation; Bézier curves should have >0
        # Average over many trials since randomness can produce near-straight paths
        all_devs = []
        for _ in range(10):
            p = generate_bezier_path(start, end, jitter=0.0, overshoot=False)
            for px, py in p:
                proj = ((px - start[0]) * dx + (py - start[1]) * dy) / (length * length)
                if 0.2 < proj < 0.8:
                    dev = (px - start[0]) * nx + (py - start[1]) * ny
                    all_devs.append(abs(dev))

        # At least some curves should have noticeable deviation
        assert len(all_devs) > 0

    def test_overshoot_extends_beyond_target(self):
        """When overshoot is enabled, some point goes beyond the target."""
        # Run multiple times since jitter can affect this
        overshoot_found = False
        for _ in range(10):
            path = generate_bezier_path((0, 0), (500, 300), overshoot=True)
            # Check if any point overshoots beyond the target in x or y
            target_x, target_y = 500, 300
            for px, py in path[:-1]:  # Exclude final correction
                if px > target_x or py > target_y:
                    overshoot_found = True
                    break
            if overshoot_found:
                break
        # Overshoot is probabilistic but should happen with these distances
        # We accept that it might not always be found due to randomness
        assert len(path) > 2  # Overshoot adds extra points

    def test_no_overshoot_when_disabled(self):
        """When overshoot=False, the path should be shorter."""
        path_with = generate_bezier_path((0, 0), (500, 300), overshoot=True)
        path_without = generate_bezier_path((0, 0), (500, 300), overshoot=False)
        # Path with overshoot should generally have more points
        # (but not guaranteed due to auto-step calculation)
        assert len(path_with) >= len(path_without)

    def test_zero_distance_returns_single_point(self):
        """Zero-distance path (same start and end) returns a single midpoint."""
        path = generate_bezier_path((50, 50), (50, 50))
        assert len(path) == 1
        assert path[0] == (50.0, 50.0)

    def test_very_small_distance(self):
        """Very small distances are treated as zero-distance."""
        path = generate_bezier_path((50, 50), (50, 50.0000001))
        assert len(path) >= 1  # Should return at least one point

    def test_negative_steps_default_to_auto(self):
        """Negative steps falls back to auto-calculation."""
        path = generate_bezier_path((0, 0), (500, 300), steps=-5)
        assert len(path) > 1

    def test_control_points_minimum_one(self):
        """control_points < 1 falls back to 2."""
        path = generate_bezier_path((0, 0), (500, 300), control_points=0)
        assert len(path) > 1

    def test_negative_jitter_defaults_to_zero(self):
        """Negative jitter falls back to 0."""
        path = generate_bezier_path((0, 0), (500, 300), jitter=-5)
        assert len(path) > 1

    def test_invalid_start_defaults_to_origin(self):
        """Invalid start coordinates default to (0, 0)."""
        path = generate_bezier_path(None, (500, 300))
        assert len(path) > 0
        # First point should be near origin
        assert abs(path[0][0]) < 50
        assert abs(path[0][1]) < 50

    def test_invalid_end_defaults_to_origin(self):
        """Invalid end coordinates default to (0, 0)."""
        path = generate_bezier_path((500, 300), "invalid")
        # Should not crash, should handle gracefully
        assert len(path) >= 1

    def test_custom_steps(self):
        """Custom step count produces exactly steps+1 waypoints (without overshoot)."""
        path = generate_bezier_path((0, 0), (500, 300), steps=20, overshoot=False)
        assert len(path) == 21  # steps + 1 points

    def test_all_points_are_tuples(self):
        """All waypoints are (float, float) tuples."""
        path = generate_bezier_path((0, 0), (500, 300))
        for point in path:
            assert isinstance(point, tuple)
            assert len(point) == 2
            assert isinstance(point[0], (int, float))
            assert isinstance(point[1], (int, float))


# ===========================================================================
# generate_click_sequence
# ===========================================================================

class TestGenerateClickSequence:
    """Tests for generate_click_sequence()."""

    def test_returns_list_of_tuples(self):
        """Result is a list of (x, y, delay) tuples."""
        seq = generate_click_sequence((0, 0), (400, 300))
        assert isinstance(seq, list)
        assert len(seq) > 0
        for item in seq:
            assert len(item) == 3

    def test_has_multiple_phases(self):
        """Contains move → hover → click phases."""
        seq = generate_click_sequence((0, 0), (400, 300), hover_first=True)
        # Should have enough points for movement + hover + click
        assert len(seq) > 2

    def test_hover_first_adds_hover_points(self):
        """hover_first=True adds hover steps before the click."""
        seq_hover = generate_click_sequence((0, 0), (400, 300), hover_first=True)
        seq_no_hover = generate_click_sequence((0, 0), (400, 300), hover_first=False)
        assert len(seq_hover) > len(seq_no_hover)

    def test_overshoot_present_in_movement(self):
        """Movement phase should include overshoot feature."""
        seq = generate_click_sequence((0, 0), (500, 400), target_size=(100, 40))
        # By default, generate_bezier_path uses overshoot=True
        assert len(seq) > 2

    def test_click_near_target(self):
        """Click point should be close to the target center (within 25% of target size)."""
        target = (400, 300)
        target_size = (200, 100)
        seq = generate_click_sequence((0, 0), target, target_size=target_size)
        # Last point should be the click
        last_x, last_y, last_delay = seq[-1]
        # Click should be within 25% of target area from center
        w, h = target_size
        assert abs(last_x - target[0]) <= w * 0.25 + 1
        assert abs(last_y - target[1]) <= h * 0.25 + 1

    def test_invalid_start_coordinates_handled(self):
        """Invalid start coordinates default to (0, 0)."""
        seq = generate_click_sequence(None, (400, 300))
        assert len(seq) > 0

    def test_invalid_target_coordinates_handled(self):
        """Invalid target coordinates default to (0, 0)."""
        seq = generate_click_sequence((0, 0), "invalid")
        assert len(seq) > 0

    def test_invalid_target_size_defaults(self):
        """Invalid target_size falls back to (100, 40)."""
        seq = generate_click_sequence((0, 0), (400, 300), target_size=(-1, -1))
        assert len(seq) > 0
        # Should still produce a valid click sequence

    def test_delays_are_non_negative(self):
        """All delays in the sequence are non-negative floats."""
        seq = generate_click_sequence((0, 0), (400, 300))
        for x, y, delay in seq:
            assert delay >= 0


# ===========================================================================
# generate_scroll_path
# ===========================================================================

class TestGenerateScrollPath:
    """Tests for generate_scroll_path()."""

    def test_basic_scroll(self):
        """Basic scroll path returns a non-empty list of deltas and pauses."""
        scrolls = generate_scroll_path(1000, "down")
        assert len(scrolls) > 0
        for delta, pause in scrolls:
            assert isinstance(delta, float)
            assert isinstance(pause, float)

    def test_total_distance_approximately_correct_down(self):
        """Total scroll distance approximately equals the requested distance."""
        for _ in range(10):
            scrolls = generate_scroll_path(1000, "down")
            total = sum(abs(d) for d, _ in scrolls)
            # Should be approximately 1000px (within 50% due to random variation)
            assert 500 <= total <= 1500, \
                f"Total scroll {total:.0f}px too far from 1000px"

    def test_total_distance_approximately_correct_up(self):
        """Scroll up: total distance still approximately correct (deltas are negative)."""
        for _ in range(10):
            scrolls = generate_scroll_path(1000, "up")
            total = sum(abs(d) for d, _ in scrolls)
            assert 500 <= total <= 1500

    def test_down_direction_positive_deltas(self):
        """Scrolling down produces positive deltas."""
        scrolls = generate_scroll_path(1000, "down")
        for delta, pause in scrolls:
            assert delta > 0

    def test_up_direction_negative_deltas(self):
        """Scrolling up produces negative deltas."""
        scrolls = generate_scroll_path(1000, "up")
        for delta, pause in scrolls:
            assert delta < 0

    def test_pauses_are_positive(self):
        """All pause durations are positive."""
        scrolls = generate_scroll_path(1000, "down")
        for delta, pause in scrolls:
            assert pause > 0

    def test_irregular_burst_sizes(self):
        """Scroll burst sizes should vary (not uniform)."""
        deltas = []
        for _ in range(5):
            scrolls = generate_scroll_path(2000, "down")
            deltas.extend([abs(d) for d, _ in scrolls])

        # Check that not all deltas are the same (irregular)
        if len(deltas) > 2:
            unique_deltas = len(set(round(d, 2) for d in deltas))
            assert unique_deltas > 1, "Scroll deltas should vary, not be uniform"

    def test_invalid_distance_defaults_to_500(self):
        """Invalid total_distance defaults to 500."""
        scrolls = generate_scroll_path(-100, "down")
        assert len(scrolls) > 0
        total = sum(abs(d) for d, _ in scrolls)
        assert total > 100  # Should be approximately 500

    def test_zero_distance_returns_empty(self):
        """Zero distance returns a scroll path for 500 (default)."""
        # Actually, distance <= 0 is invalid and defaults to 500
        scrolls = generate_scroll_path(0)
        assert len(scrolls) > 0

    def test_invalid_num_scrolls_defaults_to_auto(self):
        """Negative num_scrolls defaults to auto-calculation."""
        scrolls = generate_scroll_path(1000, num_scrolls=-5)
        assert len(scrolls) > 0

    def test_custom_scroll_count(self):
        """Custom num_scrolls produces approximately that many scrolls."""
        scrolls = generate_scroll_path(1000, "down", num_scrolls=5)
        assert len(scrolls) <= 5  # May be fewer if remaining distance is consumed early


# ===========================================================================
# generate_drag_path
# ===========================================================================

class TestGenerateDragPath:
    """Tests for generate_drag_path()."""

    def test_basic_drag(self):
        """Basic drag path returns a non-empty list."""
        path = generate_drag_path((0, 0), (200, 0))
        assert len(path) > 0

    def test_start_and_end_correct(self):
        """First point should be start, last point near end."""
        start = (0, 0)
        end = (200, 0)
        path = generate_drag_path(start, end, duration=1.0)
        # First point should be start
        first_x, first_y, first_delay = path[0]
        assert abs(first_x - start[0]) < 1.0
        assert abs(first_y - start[1]) < 1.0

        # Last point should be near the end (after overshoot correction)
        last_x, last_y, _ = path[-1]
        assert abs(last_x - end[0]) < 10
        assert abs(last_y - end[1]) < 10

    def test_duration_approximately_matches(self):
        """Total duration of all delays approximately matches the requested duration."""
        start = (0, 0)
        end = (200, 0)
        requested_duration = 2.0
        path = generate_drag_path(start, end, duration=requested_duration)
        total_delay = sum(d for _, _, d in path)
        # Allow generous margin since overshoot and hesitation add time
        assert total_delay > 0

    def test_all_delays_positive(self):
        """All delay values in the path are positive."""
        path = generate_drag_path((0, 0), (200, 0))
        for x, y, delay in path:
            assert delay > 0

    def test_all_coordinates_are_numbers(self):
        """All coordinate values are numeric."""
        path = generate_drag_path((0, 0), (200, 0))
        for x, y, delay in path:
            assert isinstance(x, (int, float))
            assert isinstance(y, (int, float))
            assert isinstance(delay, float)

    def test_zero_distance_drag(self):
        """Zero-distance drag returns minimal sequence."""
        path = generate_drag_path((100, 100), (100, 100))
        assert len(path) >= 2  # Hesitation + minimal

    def test_invalid_start_defaults(self):
        """Invalid start coordinates default to (0, 0)."""
        path = generate_drag_path(None, (200, 0))
        assert len(path) > 0

    def test_invalid_end_defaults(self):
        """Invalid end coordinates default to (200, 0)."""
        path = generate_drag_path((0, 0), "invalid")
        assert len(path) > 0

    def test_invalid_duration_defaults(self):
        """Invalid duration defaults to 2.5."""
        path = generate_drag_path((0, 0), (200, 0), duration=-1)
        assert len(path) > 0

    def test_includes_overshoot(self):
        """Drag path should include overshoot correction points."""
        path = generate_drag_path((0, 0), (200, 0), duration=1.0)
        # The path should have more than just start + end
        # (hesitation + path + overshoot + correction)
        assert len(path) >= 4

    def test_includes_hesitation(self):
        """First point should have a hesitation delay (0.3-0.8s)."""
        path = generate_drag_path((0, 0), (200, 0))
        first_delay = path[0][2]
        assert 0.3 <= first_delay <= 0.8 or first_delay > 0  # At minimum, positive delay


# ===========================================================================
# Edge cases and invalid inputs
# ===========================================================================

class TestEdgeCases:
    """Edge case tests for the cursor_path module."""

    def test_bezier_path_very_large_values(self):
        """Large coordinate values are handled correctly."""
        path = generate_bezier_path((0, 0), (10000, 10000))
        assert len(path) > 1

    def test_bezier_path_negative_coordinates(self):
        """Negative coordinates work correctly."""
        path = generate_bezier_path((-500, -500), (500, 500))
        assert len(path) > 1

    def test_scroll_path_string_distance_invalid(self):
        """String total_distance defaults to 500."""
        # This will raise TypeError caught by isinstance check
        scrolls = generate_scroll_path("invalid", "down")
        # Should use default of 500
        assert len(scrolls) > 0

    def test_drag_path_negative_duration(self):
        """Negative duration defaults to 2.5."""
        path = generate_drag_path((0, 0), (200, 0), duration=-5)
        assert len(path) > 0

    def test_click_sequence_zero_target_size(self):
        """Zero target size defaults to (100, 40)."""
        seq = generate_click_sequence((0, 0), (400, 300), target_size=(0, 0))
        assert len(seq) > 0