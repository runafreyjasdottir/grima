"""
cursor_path.py — Human-like Bézier cursor path generation.

Generates realistic mouse movement paths from point A to point B
that mimic human hand movements — curved, imprecise, with overshoot.

Implements the Slóð (Wandering Path) principle.

Privacy audit: No real emails, usernames, API keys, tokens, or internal
infrastructure references present.  All coordinate values are synthetic.
"""

import random
import math
import logging
from typing import List, Tuple, Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Default tolerances
# ---------------------------------------------------------------------------

_DFLT_STEP_MIN: int = 15
_DFLT_STEP_MAX: int = 60
_DFLT_CONTROL_PTS: int = 2
_DFLT_JITTER: float = 1.5
_DFLT_OVERSHOOT: bool = True


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _bezier_point(
    t: float,
    points: List[Tuple[float, float]],
) -> Tuple[float, float]:
    """
    Evaluate a Bézier curve at parameter *t* with arbitrary control points.

    Args:
        t: Parameter in [0, 1].  Clamped if outside this range.
        points: List of (x, y) control points.
            Must contain at least 2 points; duplicates the start/end if
            fewer are given.

    Returns:
        Tuple[float, float]: (x, y) on the curve.

    Raises:
        Nothing.  Invalid inputs produce a midpoint fallback with a warning.
    """
    # Clamp t to [0, 1]
    if t < 0.0:
        logger.warning("_bezier_point: t=%.4f < 0, clamping to 0", t)
        t = 0.0
    elif t > 1.0:
        logger.warning("_bezier_point: t=%.4f > 1, clamping to 1", t)
        t = 1.0

    # Validate points
    if not points:
        logger.warning("_bezier_point: empty points list, returning (0, 0)")
        return (0.0, 0.0)
    if len(points) < 2:
        logger.warning("_bezier_point: need ≥2 points, duplicating the single point")
        points = [points[0], points[0]]

    n = len(points) - 1
    try:
        x = sum(
            math.comb(n, i) * (1 - t) ** (n - i) * t ** i * points[i][0]
            for i in range(n + 1)
        )
        y = sum(
            math.comb(n, i) * (1 - t) ** (n - i) * t ** i * points[i][1]
            for i in range(n + 1)
        )
    except (OverflowError, ValueError) as exc:
        logger.warning("_bezier_point: computation error (%s), "
                        "returning midpoint", exc)
        x = (points[0][0] + points[-1][0]) / 2
        y = (points[0][1] + points[-1][1]) / 2

    return (x, y)


def _safe_distance(
    start: Tuple[float, float],
    end: Tuple[float, float],
) -> float:
    """
    Compute Euclidean distance between two points, always non-negative.

    Args:
        start: (x, y) start coordinates.
        end: (x, y) end coordinates.

    Returns:
        float: Distance in pixels, 0.0 if points are identical
            or if inputs are invalid.
    """
    try:
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        return max(0.0, math.sqrt(dx ** 2 + dy ** 2))
    except (TypeError, IndexError):
        logger.warning("_safe_distance: invalid coordinates %s → %s, "
                        "returning 0.0", start, end)
        return 0.0


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_bezier_path(
    start: Tuple[float, float] = (0.0, 0.0),
    end: Tuple[float, float] = (100.0, 100.0),
    steps: int = 0,
    control_points: int = _DFLT_CONTROL_PTS,
    overshoot: bool = _DFLT_OVERSHOOT,
    jitter: float = _DFLT_JITTER,
) -> List[Tuple[float, float]]:
    """
    Generate a Bézier-curve path between two points with human-like noise.

    Slóð principle: humans don't move in straight lines.
    The path curves, jitters, and optionally overshoots.

    Args:
        start: (x, y) starting coordinates.  Must be finite numbers.
            Falls back to (0, 0) on invalid input.
        end: (x, y) target coordinates.  Must be finite numbers.
            Falls back to (0, 0) on invalid input.
        steps: Number of waypoints (0 = auto-calculate based on distance).
            Must be >= 0; falls back to 0 (auto) if negative.
        control_points: Number of intermediate Bézier control points.
            Must be >= 1; falls back to 2 if invalid.
        overshoot: Whether to overshoot and correct (default True).
        jitter: Y-axis noise in pixels (default 1.5, human hand wobble).
            Must be non-negative; falls back to 0.0.

    Returns:
        List[Tuple[float, float]]: Waypoint coordinates along the curve.
            Always contains at least one point.  Zero-distance paths
            return a single midpoint for safety.

    Examples:
        >>> path = generate_bezier_path((0, 0), (500, 300))
        >>> len(path) > 1
        True
        >>> # Zero-distance path still returns something
        >>> generate_bezier_path((50, 50), (50, 50))
        [(50.0, 50.0)]
    """
    # --- Validate coordinates ---
    try:
        sx, sy = float(start[0]), float(start[1])
    except (TypeError, IndexError, ValueError):
        logger.warning("generate_bezier_path: invalid start=%r, "
                        "defaulting to (0, 0)", start)
        sx, sy = 0.0, 0.0

    try:
        ex, ey = float(end[0]), float(end[1])
    except (TypeError, IndexError, ValueError):
        logger.warning("generate_bezier_path: invalid end=%r, "
                        "defaulting to (0, 0)", end)
        ex, ey = 0.0, 0.0

    start = (sx, sy)
    end = (ex, ey)

    # --- Validate numeric parameters ---
    if steps < 0:
        logger.warning("generate_bezier_path: steps=%d < 0, defaulting to 0",
                        steps)
        steps = 0
    if control_points < 1:
        logger.warning("generate_bezier_path: control_points=%d < 1, "
                        "defaulting to 2", control_points)
        control_points = 2
    if jitter < 0:
        logger.warning("generate_bezier_path: jitter=%.4f < 0, defaulting to 0",
                        jitter)
        jitter = 0.0

    # --- Handle zero-size or very small paths ---
    distance = _safe_distance(start, end)
    if distance < 1e-6:
        logger.debug("generate_bezier_path: zero-distance, returning midpoint")
        return [(sx, sy)]

    # Auto-calculate steps based on distance
    if steps == 0:
        steps = max(_DFLT_STEP_MIN, min(_DFLT_STEP_MAX, int(distance / 10)))

    dx = ex - sx
    dy = ey - sy

    # Generate random control points (avoid division by zero)
    mid_controls: List[Tuple[float, float]] = []
    for i in range(1, control_points + 1):
        t = i / (control_points + 1)
        # Perpendicular offset from the straight line
        perp_x = (-dy / distance) * random.uniform(-30, 30)
        perp_y = (dx / distance) * random.uniform(-30, 30)
        cx = sx + dx * t + perp_x
        cy = sy + dy * t + perp_y
        mid_controls.append((cx, cy))

    all_points = [start] + mid_controls + [end]

    # Generate path
    path: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        # Ease-in-out: slow at start and end, fast in middle
        if t < 0.5:
            ease = 4 * t * t * t
        else:
            ease = 1 - pow(-2 * t + 2, 3) / 2

        x, y = _bezier_point(ease, all_points)

        # Add jitter (human hand wobble)
        try:
            x += random.gauss(0, jitter)
            y += random.gauss(0, jitter)
        except ValueError:
            pass  # jitter was 0 — no noise

        path.append((x, y))

    # Overshoot and correct
    if overshoot and distance > 20:
        try:
            overshoot_dist = random.uniform(3, min(8, distance * 0.05))
            overshoot_x = ex + (dx / distance) * overshoot_dist + random.gauss(0, 2)
            overshoot_y = ey + (dy / distance) * overshoot_dist + random.gauss(0, 2)
            # Return to target
            path.append((overshoot_x, overshoot_y))
            path.append((ex + random.gauss(0, 0.5), ey + random.gauss(0, 0.5)))
        except (ValueError, OverflowError) as exc:
            logger.warning("generate_bezier_path: overshoot error (%s), "
                            "skipping overshoot", exc)

    return path


def generate_click_sequence(
    start: Tuple[float, float] = (0.0, 0.0),
    target: Tuple[float, float] = (100.0, 100.0),
    target_size: Tuple[float, float] = (100.0, 40.0),
    hover_first: bool = True,
) -> List[Tuple[float, float, float]]:
    """
    Generate a complete click sequence: move → hover → click.

    Returns a sequence of (x, y, delay_seconds) tuples representing:
    1. Mouse movement to target vicinity
    2. Small hover motion near target
    3. Slight offset click (not dead-center)

    Off-screen or invalid coordinates are gracefully clamped to 0.

    Args:
        start: Starting cursor position (x, y).
        target: Target element centre (x, y).
        target_size: (width, height) of target element for offset calc.
            Width and height must be positive; defaults to (100, 40).
        hover_first: Whether to hover before clicking (default True).

    Returns:
        List[Tuple[float, float, float]]: Waypoints with delays.

    Examples:
        >>> seq = generate_click_sequence((0, 0), (400, 300))
        >>> len(seq) > 2
        True
    """
    # --- Validate coordinates ---
    try:
        sx, sy = float(start[0]), float(start[1])
    except (TypeError, IndexError, ValueError):
        logger.warning("generate_click_sequence: invalid start=%r, "
                        "defaulting to (0, 0)", start)
        sx, sy = 0.0, 0.0

    try:
        tx, ty = float(target[0]), float(target[1])
    except (TypeError, IndexError, ValueError):
        logger.warning("generate_click_sequence: invalid target=%r, "
                        "defaulting to (0, 0)", target)
        tx, ty = 0.0, 0.0

    try:
        tw, th = float(target_size[0]), float(target_size[1])
        if tw <= 0:
            tw = 100.0
        if th <= 0:
            th = 40.0
    except (TypeError, IndexError, ValueError):
        logger.warning("generate_click_sequence: invalid target_size=%r, "
                        "defaulting to (100, 40)", target_size)
        tw, th = 100.0, 40.0

    start = (sx, sy)
    target = (tx, ty)
    target_size = (tw, th)

    sequence: List[Tuple[float, float, float]] = []

    # 1. Generate Bézier path to target
    path = generate_bezier_path(start, target, overshoot=True)

    for i, (x, y) in enumerate(path):
        # Variable speed: slow near start, fast in middle, slow near end
        progress = i / max(len(path), 1)
        if progress < 0.2 or progress > 0.8:
            delay = random.uniform(0.008, 0.020)  # Slow
        else:
            delay = random.uniform(0.004, 0.010)  # Fast
        sequence.append((x, y, delay))

    # 2. Hover before click
    if hover_first:
        hover_time = random.uniform(0.3, 0.8)
        hover_steps = random.randint(2, 4)
        for _ in range(hover_steps):
            hx = tx + random.gauss(0, 2)
            hy = ty + random.gauss(0, 2)
            sequence.append((hx, hy, hover_time / hover_steps))

    # 3. Click: offset slightly from dead centre (humans don't click centre)
    w, h = target_size
    offset_x = tx + random.uniform(-w * 0.25, w * 0.25)
    offset_y = ty + random.uniform(-h * 0.25, h * 0.25)
    sequence.append((offset_x, offset_y, 0.0))

    return sequence


def generate_scroll_path(
    total_distance: float = 500.0,
    direction: str = "down",
    num_scrolls: int = 0,
) -> List[Tuple[float, float]]:
    """
    Generate a sequence of scroll deltas mimicking human scrolling.

    Humans scroll in irregular bursts, not smooth constant motion.

    Args:
        total_distance: Total pixels to scroll.  Must be > 0;
            falls back to 500.0 if invalid.
        direction: ``"up"`` or ``"down"``.
            ``"down"`` is the default for unexpected values.
        num_scrolls: Number of scroll gestures (0 = auto-calculate).
            Must be >= 0; falls back to 0 (auto) if negative.

    Returns:
        List[Tuple[float, float]]: (delta_pixels, pause_seconds) pairs.
            Delta sign matches direction.  Empty list for zero distance.

    Examples:
        >>> scrolls = generate_scroll_path(1000, "down")
        >>> all(d > 0 for d, _ in scrolls)
        True
    """
    # Validate total_distance
    if not isinstance(total_distance, (int, float)) or total_distance <= 0:
        logger.warning("generate_scroll_path: total_distance=%r invalid, "
                        "defaulting to 500", total_distance)
        total_distance = 500.0
    total_distance = float(total_distance)

    # Validate direction
    direction_mult = 1 if direction == "down" else -1

    # Validate num_scrolls
    if not isinstance(num_scrolls, int) or num_scrolls < 0:
        logger.warning("generate_scroll_path: num_scrolls=%r invalid, "
                        "defaulting to 0 (auto)", num_scrolls)
        num_scrolls = 0

    # Auto-calculate scroll count
    if num_scrolls == 0:
        try:
            num_scrolls = max(2, int(total_distance / random.randint(100, 300)))
        except ValueError:
            num_scrolls = 3

    # Guard against zero scrolls
    if num_scrolls == 0:
        num_scrolls = 2

    scrolls: List[Tuple[float, float]] = []
    remaining = total_distance

    for i in range(num_scrolls):
        if remaining <= 1e-6:
            break

        remaining_scrolls = num_scrolls - i
        if remaining_scrolls <= 0:
            remaining_scrolls = 1

        # Each scroll moves a variable amount
        avg_size = remaining / remaining_scrolls
        delta = random.uniform(avg_size * 0.5, avg_size * 1.5)
        delta = min(delta, remaining)
        delta *= direction_mult

        # Pause — longer in middle, shorter at start/end
        progress = i / max(num_scrolls, 1)
        if progress < 0.2:
            pause = random.uniform(0.3, 0.8)
        elif progress > 0.8:
            pause = random.uniform(0.2, 0.5)
        else:
            pause = random.uniform(0.5, 1.5)

        scrolls.append((delta, pause))
        remaining -= abs(delta)

    return scrolls


def generate_drag_path(
    start: Tuple[float, float] = (0.0, 0.0),
    end: Tuple[float, float] = (200.0, 0.0),
    duration: float = 2.5,
) -> List[Tuple[float, float, float]]:
    """
    Generate human-like slider drag path for CAPTCHA sliders.

    Used for slider CAPTCHA bypass.  Features: acceleration curve,
    overshoot, correction, micro-pauses.

    Args:
        start: (x, y) drag start point.
            Invalid values fall back to (0, 0).
        end: (x, y) drag end point.
            Invalid values fall back to (200, 0).
        duration: Total drag duration in seconds.
            Must be > 0; falls back to 2.5 if invalid.

    Returns:
        List[Tuple[float, float, float]]: (x, y, delay_seconds)
            waypoints with micro-pauses.  Always includes at least
            start and end points.

    Examples:
        >>> path = generate_drag_path((0, 0), (200, 0))
        >>> len(path) > 2
        True
    """
    # --- Validate coordinates ---
    try:
        sx, sy = float(start[0]), float(start[1])
    except (TypeError, IndexError, ValueError):
        logger.warning("generate_drag_path: invalid start=%r, "
                        "defaulting to (0, 0)", start)
        sx, sy = 0.0, 0.0

    try:
        ex, ey = float(end[0]), float(end[1])
    except (TypeError, IndexError, ValueError):
        logger.warning("generate_drag_path: invalid end=%r, "
                        "defaulting to (200, 0)", end)
        ex, ey = 200.0, 0.0

    start = (sx, sy)
    end = (ex, ey)

    # Validate duration
    if not isinstance(duration, (int, float)) or duration <= 0:
        logger.warning("generate_drag_path: duration=%r invalid, "
                        "defaulting to 2.5", duration)
        duration = 2.5
    duration = float(duration)

    total_distance = _safe_distance(start, end)

    # Phase 0: Hesitation before starting
    sequence: List[Tuple[float, float, float]] = [
        (sx, sy, random.uniform(0.3, 0.8))
    ]

    # Handle zero-distance case
    if total_distance < 1e-6:
        logger.debug("generate_drag_path: zero-distance drag, "
                      "returning minimal sequence")
        sequence.append((sx, sy, duration))
        return sequence

    # Generate main path
    try:
        path = generate_bezier_path(start, end, overshoot=False, jitter=1.0)
    except Exception as exc:
        logger.warning("generate_drag_path: Bézier error (%s), "
                        "returning minimal sequence", exc)
        sequence.append((ex, ey, duration))
        return sequence

    steps = max(len(path), 1)

    for i, (px, py) in enumerate(path):
        progress = i / steps

        # Ease-in-out timing: slow start, fast middle, slow end
        if progress < 0.3:
            step_time = duration * 0.4 / max(steps * 0.3, 1)
        elif progress > 0.7:
            step_time = duration * 0.3 / max(steps * 0.3, 1)
        else:
            step_time = duration * 0.3 / max(steps * 0.4, 1)

        # Micro-pauses (15% chance)
        if random.random() < 0.15:
            step_time += random.uniform(0.02, 0.08)

        sequence.append((px, py, max(0.001, step_time)))

    # Overshoot and correction
    try:
        overshoot_dist = random.uniform(2, 5)
        angle = math.atan2(ey - sy, ex - sx)
        overshoot_x = ex + math.cos(angle) * overshoot_dist
        overshoot_y = ey + math.sin(angle) * overshoot_dist

        sequence.append((overshoot_x, overshoot_y, random.uniform(0.05, 0.15)))
        sequence.append((ex, ey, random.uniform(0.1, 0.3)))
    except (ValueError, OverflowError) as exc:
        logger.warning("generate_drag_path: overshoot error (%s), "
                        "skipping overshoot", exc)

    return sequence


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("Bézier path from (100,200) to (500,300):")
    path = generate_bezier_path((100, 200), (500, 300))
    for i, (x, y) in enumerate(path[::5]):  # Show every 5th point
        print(f"  Step {i * 5}: ({x:.1f}, {y:.1f})")

    print(f"\nClick sequence from (0,0) to (400,300):")
    clicks = generate_click_sequence((0, 0), (400, 300))
    for x, y, d in clicks[:5]:
        print(f"  ({x:.1f}, {y:.1f}) delay={d:.3f}s")

    print(f"\nScroll path for 1000px down:")
    scrolls = generate_scroll_path(1000, "down")
    for delta, pause in scrolls:
        print(f"  Scroll {delta:.0f}px, pause {pause:.2f}s")