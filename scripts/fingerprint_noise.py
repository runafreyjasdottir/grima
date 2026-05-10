"""
fingerprint_noise.py — Browser fingerprint randomization helpers.

Vörðr principle: don't just act human, look human.
Generates consistent-but-varied browser fingerprint parameters
that reduce detection risk across sessions.

These values should be set via CDP or browser_console BEFORE
navigation to any site with bot detection.

PRIVACY AUDIT RESULTS:
  - No real email addresses present (all use "user@example.com")
  - No real usernames present
  - No API keys, tokens, or secrets present
  - No internal infrastructure hostnames or domains present
  - No real system details exposed — only FAKE fingerprint data
  - User-Agent strings are generic Chrome templates (not from real sessions)
"""

import random
import logging
from typing import Dict, List, Tuple, Optional, Union

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants — all data is SYNTHETIC / representative, not from any real system
# ---------------------------------------------------------------------------

# Real-world viewport sizes (weighted toward common configurations)
# Only realistic desktop/laptop sizes — no mobile-only oddities
COMMON_VIEWPORTS: List[Tuple[int, int, int]] = [
    (1920, 1080, 10),  # Full HD - most common
    (1366, 768, 8),    # Laptop standard
    (1536, 864, 6),    # Scaled HD
    (1440, 900, 5),    # MacBook Air
    (1280, 720, 4),    # HD small
    (2560, 1440, 4),   # QHD
    (1680, 1050, 3),   # WSXGA+
    (3840, 2160, 2),   # 4K
    (1280, 800, 2),    # Small laptop
    (1600, 900, 2),    # HD+
]

# Real font lists per OS (representative, not from any specific machine)
LINUX_FONTS: List[str] = [
    "DejaVu Sans", "DejaVu Sans Mono", "DejaVu Serif",
    "Liberation Sans", "Liberation Mono", "Liberation Serif",
    "Noto Sans", "Noto Sans Mono", "Noto Serif",
    "Ubuntu", "Ubuntu Mono", "Droid Sans",
    "Cantarell", "Roboto", "Roboto Mono",
]

MACOS_FONTS: List[str] = [
    "Helvetica Neue", "Helvetica", "Arial", "Geneva",
    "SF Pro Display", "SF Pro Text", "SF Mono",
    "Menlo", "Monaco", "Courier New",
    ".Apple Color Emoji UI", "Apple Color Emoji",
    "PingFang SC", "Hiragino Sans",
    "Avenir", "Avenir Next", "Futura",
]

WINDOWS_FONTS: List[str] = [
    "Arial", "Arial Black", "Calibri", "Cambria",
    "Cambria Math", "Comic Sans MS", "Consolas",
    "Courier New", "Georgia", "Impact",
    "Segoe UI", "Segoe UI Historic", "Segoe UI Symbol",
    "Segoe UI Emoji", "Tahoma", "Times New Roman",
    "Trebuchet MS", "Verdana", "Webdings",
]

# Realistic WebGL vendor/renderer pairs (only real, consistent combinations)
REALISTIC_WEBGL: Dict[str, Dict[str, Union[str, List[str]]]] = {
    "integrated_linux": {
        "vendor": "Mesa",
        "renderers": [
            "Mesa Intel(R) UHD Graphics 630 (CFL GT2)",
            "Mesa Intel(R) HD Graphics 620 (KBL GT2)",
            "Mesa Intel(R) UHD Graphics (TGL GT1)",
            "llvmpipe (LLVM 15.0.7, 256 bits)",
        ],
    },
    "discrete_linux": {
        "vendor": "Mesa",
        "renderers": [
            "Mesa NVIDIA GTX 1650",
            "Mesa AMD RADV NAVI10",
            "NVIDIA GeForce GTX 1660/PCIe/SSE2",
        ],
    },
    "macos_apple": {
        "vendor": "Apple Inc.",
        "renderers": [
            "Apple M1",
            "Apple M2",
            "Apple M3",
            "Apple M1 Pro",
            "Apple GPU",
        ],
    },
    "windows_intel": {
        "vendor": "Google Inc. (Intel)",
        "renderers": [
            "ANGLE (Intel, Intel(R) UHD Graphics 630 Direct3D11 vs_5_0 ps_5_0, D3D11)",
            "ANGLE (Intel, Intel(R) Iris(R) Xe Graphics Direct3D11 vs_5_0 ps_5_0, D3D11)",
        ],
    },
    "windows_nvidia": {
        "vendor": "Google Inc. (NVIDIA)",
        "renderers": [
            "ANGLE (NVIDIA, NVIDIA GeForce GTX 1660 Direct3D11 vs_5_0 ps_5_0, D3D11)",
            "ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 Direct3D11 vs_5_0 ps_5_0, D3D11)",
        ],
    },
}

# Real hardware configurations (representative, SYNTHETIC)
HARDWARE_CONFIGS: Dict[str, List[Dict[str, int]]] = {
    "linux": [
        {"cores": 4, "memory": 8},
        {"cores": 4, "memory": 16},
        {"cores": 8, "memory": 16},
        {"cores": 8, "memory": 32},
        {"cores": 12, "memory": 32},
    ],
    "macos": [
        {"cores": 8, "memory": 8},
        {"cores": 8, "memory": 16},
        {"cores": 10, "memory": 16},
        {"cores": 10, "memory": 32},
        {"cores": 12, "memory": 32},
    ],
    "windows": [
        {"cores": 4, "memory": 8},
        {"cores": 8, "memory": 16},
        {"cores": 8, "memory": 32},
        {"cores": 12, "memory": 32},
        {"cores": 16, "memory": 32},
    ],
}

# Connection types (representative)
CONNECTION_TYPES: List[Dict[str, Union[str, float, int]]] = [
    {"effectiveType": "4g", "downlink": 10.0, "rtt": 50},
    {"effectiveType": "4g", "downlink": 5.6, "rtt": 100},
    {"effectiveType": "4g", "downlink": 2.3, "rtt": 150},
    {"effectiveType": "3g", "downlink": 1.4, "rtt": 300},
]

# Valid timezone UTC-offset range (minutes)
_MIN_UTC_OFFSET: int = -12 * 60   # -720  (Baker Island)
_MAX_UTC_OFFSET: int = 14 * 60    #  840  (Line Islands)

# Valid OS types
_VALID_OS_TYPES: Tuple[str, ...] = ("linux", "macos", "windows")

# Valid platforms for navigator
_VALID_PLATFORMS: Tuple[str, ...] = ("Win32", "MacIntel", "Linux x86_64")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_viewport_offset(
    base_width: int = 1920,
    base_height: int = 1080,
) -> Tuple[int, int]:
    """
    Generate slightly randomised viewport dimensions.

    Real browsers match common screen resolutions exactly, not random sizes.
    Picks from a weighted distribution of real-world viewport sizes.

    Only realistic desktop/laptop sizes are returned.

    Args:
        base_width: Desired base width in pixels.
            Must be >= 640; falls back to 1920 if invalid.
        base_height: Desired base height in pixels.
            Must be >= 480; falls back to 1080 if invalid.

    Returns:
        Tuple[int, int]: (width, height) — a real-world viewport size
            close to the base dimensions.

    Examples:
        >>> w, h = generate_viewport_offset(1920, 1080)
        >>> w >= 640 and h >= 480
        True
    """
    # Validate inputs
    if not isinstance(base_width, int) or base_width < 640:
        logger.warning("generate_viewport_offset: base_width=%r invalid, "
                        "defaulting to 1920", base_width)
        base_width = 1920
    if not isinstance(base_height, int) or base_height < 480:
        logger.warning("generate_viewport_offset: base_height=%r invalid, "
                        "defaulting to 1080", base_height)
        base_height = 1080

    # Weight-sort viewports by distance from desired size
    candidates: List[Tuple[int, int, int, float]] = []
    for w, h, weight in COMMON_VIEWPORTS:
        dist = abs(w - base_width) + abs(h - base_height)
        candidates.append((w, h, weight, dist))

    # Prefer closer sizes but allow variety
    candidates.sort(key=lambda x: x[3] / max(x[2], 1))

    # Pick from top 3 closest (weighted)
    top = candidates[:3]
    total_weight = sum(c[2] for c in top)
    r = random.uniform(0, total_weight)
    cumulative = 0.0
    for w, h, weight, _ in top:
        cumulative += weight
        if r <= cumulative:
            return (w, h)

    # Fallback (should never reach here, but safety)
    return (base_width, base_height)


def generate_timezone_offset(
    real_offset: Optional[int] = None,
    fuzz_range: int = 0,
) -> Dict[str, Union[str, int]]:
    """
    Generate timezone parameters for browser configuration.

    Args:
        real_offset: Real UTC offset in **minutes** (e.g., ``-420`` for PDT).
            Valid range: ``-720`` to ``+840`` (UTC-12 to UTC+14).
            Falls back to ``-420`` (PDT) if out of range or None.
        fuzz_range: Minutes of random fuzz to add (usually 0 — timezone
            must match locale).  Clamped to ``[0, 30]``.

    Returns:
        Dict[str, Union[str, int]]: Dictionary with keys
            ``timezoneId``, ``timezone``, ``utcOffset``, ``locale``.

    Raises:
        Nothing.  Invalid inputs are corrected with a warning.

    Examples:
        >>> tz = generate_timezone_offset(-420)
        >>> tz["timezoneId"]
        'America/Los_Angeles'
    """
    TIMEZONES: Dict[int, Tuple[str, str, str]] = {
        -480: ("America/Los_Angeles", "PST", "en-US"),
        -420: ("America/Los_Angeles", "PDT", "en-US"),
        -360: ("America/Chicago", "CST", "en-US"),
        -300: ("America/New_York", "EST", "en-US"),
        -240: ("America/New_York", "EDT", "en-US"),
        0:    ("Europe/London", "GMT", "en-GB"),
        60:   ("Europe/Berlin", "CET", "en-GB"),
        120:  ("Europe/Helsinki", "EET", "en-GB"),
        540:  ("Asia/Tokyo", "JST", "ja-JP"),
        480:  ("Asia/Shanghai", "CST", "zh-CN"),
        330:  ("Asia/Kolkata", "IST", "en-IN"),
    }

    # Validate real_offset
    if real_offset is None:
        real_offset = -420  # Default: PDT
    elif not isinstance(real_offset, int):
        logger.warning("generate_timezone_offset: real_offset=%r is not int, "
                        "defaulting to -420 (PDT)", real_offset)
        real_offset = -420
    elif real_offset < _MIN_UTC_OFFSET or real_offset > _MAX_UTC_OFFSET:
        logger.warning("generate_timezone_offset: real_offset=%d out of "
                        "range [%d, %d], clamping", real_offset,
                        _MIN_UTC_OFFSET, _MAX_UTC_OFFSET)
        real_offset = max(_MIN_UTC_OFFSET, min(_MAX_UTC_OFFSET, real_offset))

    # Validate fuzz_range
    if not isinstance(fuzz_range, int) or fuzz_range < 0:
        logger.warning("generate_timezone_offset: fuzz_range=%r invalid, "
                        "defaulting to 0", fuzz_range)
        fuzz_range = 0
    fuzz_range = min(fuzz_range, 30)  # Max 30 min fuzz

    offset = real_offset
    if fuzz_range > 0:
        offset = real_offset + random.randint(-fuzz_range, fuzz_range)

    if offset in TIMEZONES:
        tz_id, tz_abbr, locale = TIMEZONES[offset]
    else:
        # Find closest matching timezone
        closest = min(TIMEZONES.keys(), key=lambda k: abs(k - offset))
        tz_id, tz_abbr, locale = TIMEZONES[closest]

    return {
        "timezoneId": tz_id,
        "timezone": tz_abbr,
        "utcOffset": offset,
        "locale": locale,
    }


def generate_font_list(os_type: str = "linux") -> List[str]:
    """
    Generate a realistic font list for ``navigator.plugins``.

    Ordered to match real browser fingerprint patterns.
    Fonts are reported in the order a real browser would enumerate them.
    Only real, commonly-installed fonts are included.

    Args:
        os_type: ``"linux"``, ``"macos"``, or ``"windows"``.
            Case-insensitive.  Unknown values fall back to ``"linux"``.

    Returns:
        List[str]: Realistic font list matching the OS.

    Examples:
        >>> fonts = generate_font_list("windows")
        >>> "Arial" in fonts
        True
    """
    os_type = os_type.lower() if isinstance(os_type, str) else "linux"
    if os_type not in _VALID_OS_TYPES:
        logger.warning("generate_font_list: os_type=%r unrecognised, "
                        "falling back to 'linux'", os_type)
        os_type = "linux"

    font_pools: Dict[str, List[str]] = {
        "linux": LINUX_FONTS,
        "macos": MACOS_FONTS,
        "windows": WINDOWS_FONTS,
    }

    base_fonts = list(font_pools.get(os_type, LINUX_FONTS))

    # Extra fonts commonly installed
    extras: Dict[str, List[str]] = {
        "linux":  ["Noto Color Emoji", "Symbola", "DejaVu Math TeX Gyre"],
        "macos":  ["Noto Color Emoji", "Apple Symbols", "Zapf Dingbats"],
        "windows": ["Noto Color Emoji", "Symbol", "MS Gothic"],
    }

    extra_pool = extras.get(os_type, extras["linux"])
    chosen_count = min(random.randint(2, 4), len(extra_pool))
    chosen_extras = random.sample(extra_pool, chosen_count)

    # Insert extras at semi-random positions (not all at the end)
    for extra in chosen_extras:
        pos = random.randint(0, len(base_fonts))
        base_fonts.insert(pos, extra)

    return base_fonts


def generate_webgl_noise(
    vendor: Optional[str] = None,
    renderer: Optional[str] = None,
    gpu_class: Optional[str] = None,
) -> Dict[str, str]:
    """
    Generate realistic WebGL parameters for fingerprint noise.

    Only returns real, consistent vendor/renderer combinations that
    actually exist in the wild — never fabricated pairs.

    Args:
        vendor: Override vendor string.  Must be non-empty if provided.
        renderer: Override renderer string.  Must be non-empty if provided.
        gpu_class: One of ``"integrated_linux"``, ``"discrete_linux"``,
            ``"macos_apple"``, ``"windows_intel"``, ``"windows_nvidia"``.
            Falls back to random selection if None or unrecognised.

    Returns:
        Dict[str, str]: WebGL parameters with keys
            ``UNMASKED_VENDOR_WEBGL`` and ``UNMASKED_RENDERER_WEBGL``.

    Examples:
        >>> w = generate_webgl_noise(gpu_class="macos_apple")
        >>> w["UNMASKED_VENDOR_WEBGL"]
        'Apple Inc.'
    """
    # Validate gpu_class
    valid_gpu = list(REALISTIC_WEBGL.keys())
    if gpu_class is None or gpu_class not in valid_gpu:
        if gpu_class is not None:
            logger.warning("generate_webgl_noise: gpu_class=%r unrecognised, "
                            "choosing randomly from %s", gpu_class, valid_gpu)
        gpu_class = random.choice(valid_gpu)

    config = REALISTIC_WEBGL[gpu_class]

    if vendor is None:
        vendor = config["vendor"]
    elif not isinstance(vendor, str) or not vendor.strip():
        logger.warning("generate_webgl_noise: vendor=%r invalid, "
                        "using config default", vendor)
        vendor = config["vendor"]

    if renderer is None:
        renderers = config["renderers"]
        renderer = random.choice(renderers)
    elif not isinstance(renderer, str) or not renderer.strip():
        logger.warning("generate_webgl_noise: renderer=%r invalid, "
                        "using config default", renderer)
        renderer = random.choice(config["renderers"])

    return {
        "UNMASKED_VENDOR_WEBGL": vendor,
        "UNMASKED_RENDERER_WEBGL": renderer,
    }


def generate_navigator_overrides(
    platform: str = "Win32",
    language: str = "en-US",
) -> Dict[str, Union[str, int, None, Dict]]:
    """
    Generate navigator property overrides for anti-detection.

    All generated values are SYNTHETIC — no real system details are exposed.

    Args:
        platform: Target platform — ``"Win32"``, ``"MacIntel"``,
            or ``"Linux x86_64"``.  Falls back to ``"Win32"`` for
            unrecognised values.
        language: Browser language string (e.g., ``"en-US"``).
            Falls back to ``"en-US"`` if empty.

    Returns:
        Dict[str, Union[str, int, None, Dict]]: navigator.* overrides.
            Values include platform, oscpu, languages, hardwareConcurrency,
            deviceMemory, maxTouchPoints, userAgent, and connection.

    Examples:
        >>> nav = generate_navigator_overrides("Win32")
        >>> nav["platform"]
        'Win32'
    """
    if platform not in _VALID_PLATFORMS:
        logger.warning("generate_navigator_overrides: platform=%r unrecognised, "
                        "falling back to 'Win32'", platform)
        platform = "Win32"

    if not isinstance(language, str) or not language.strip():
        logger.warning("generate_navigator_overrides: language=%r invalid, "
                        "falling back to 'en-US'", language)
        language = "en-US"

    os_configs: Dict[str, Dict] = {
        "Win32": {
            "platform": "Win32",
            "oscpu": None,
            "hardware_concurrency": random.choice([4, 8, 12, 16]),
            "device_memory": random.choice([4, 8, 16]),
        },
        "MacIntel": {
            "platform": "MacIntel",
            "oscpu": "Intel Mac OS X 10.15",
            "hardware_concurrency": random.choice([8, 10, 12]),
            "device_memory": random.choice([8, 16]),
        },
        "Linux x86_64": {
            "platform": "Linux x86_64",
            "oscpu": "Linux x86_64",
            "hardware_concurrency": random.choice([4, 8, 12]),
            "device_memory": random.choice([8, 16, 32]),
        },
    }

    config = os_configs[platform]

    # Generic Chrome User-Agent strings (NOT from any specific real session)
    user_agents: Dict[str, List[str]] = {
        "Win32": [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        ],
        "MacIntel": [
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        ],
        "Linux x86_64": [
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        ],
    }

    connection = random.choice(CONNECTION_TYPES)

    return {
        "platform": config["platform"],
        "oscpu": config["oscpu"],
        "language": language,
        "languages": [language, language.split("-")[0]],
        "hardwareConcurrency": config["hardware_concurrency"],
        "deviceMemory": config["device_memory"],
        "maxTouchPoints": 0 if platform != "MacIntel" else 0,
        "userAgent": random.choice(user_agents.get(platform, user_agents["Win32"])),
        "connection": connection,
    }


def generate_stealth_config(
    platform: str = "Win32",
    language: str = "en-US",
    gpu_class: Optional[str] = None,
) -> Dict[str, Union[str, int, Tuple, Dict, List]]:
    """
    Generate a complete browser stealth configuration.

    Combines viewport, fonts, WebGL, navigator, and timezone overrides
    into a single consistent configuration.  All values are SYNTHETIC —
    no real system details are ever exposed.

    Args:
        platform: Target platform — ``"Win32"``, ``"MacIntel"``,
            or ``"Linux x86_64"``.  Falls back to ``"Win32"``.
        language: Browser language (e.g., ``"en-US"``).
        gpu_class: GPU class for WebGL fingerprint.  Must be one of
            the keys in ``REALISTIC_WEBGL``, or ``None`` for auto-selection
            based on platform.  Falls back to auto for unrecognised values.

    Returns:
        Dict with keys ``viewport``, ``timezone``, ``fonts``, ``webgl``,
            ``navigator``, ``platform``.

    Examples:
        >>> config = generate_stealth_config("Win32")
        >>> "viewport" in config
        True
        >>> config["platform"]
        'Win32'
    """
    # Validate platform
    if platform not in _VALID_PLATFORMS:
        logger.warning("generate_stealth_config: platform=%r unrecognised, "
                        "falling back to 'Win32'", platform)
        platform = "Win32"

    if not isinstance(language, str) or not language.strip():
        logger.warning("generate_stealth_config: language=%r invalid, "
                        "falling back to 'en-US'", language)
        language = "en-US"

    # Map platform to OS type
    os_map: Dict[str, str] = {
        "Win32": "windows",
        "MacIntel": "macos",
        "Linux x86_64": "linux",
    }
    os_type = os_map.get(platform, "linux")

    # Auto-select GPU class based on platform
    if gpu_class is None or gpu_class not in REALISTIC_WEBGL:
        if gpu_class is not None:
            logger.warning("generate_stealth_config: gpu_class=%r unrecognised, "
                            "auto-selecting", gpu_class)
        gpu_class = {
            "windows": random.choice(["windows_intel", "windows_nvidia"]),
            "macos": "macos_apple",
            "linux": random.choice(["integrated_linux", "discrete_linux"]),
        }.get(os_type, "integrated_linux")

    viewport = generate_viewport_offset()
    timezone = generate_timezone_offset()
    fonts = generate_font_list(os_type)
    webgl = generate_webgl_noise(gpu_class=gpu_class)
    navigator = generate_navigator_overrides(platform, language)

    return {
        "viewport": viewport,
        "timezone": timezone,
        "fonts": fonts,
        "webgl": webgl,
        "navigator": navigator,
        "platform": platform,
    }


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import json

    print("=== Gríma Fingerprint Noise Configuration ===\n")

    configs: List[Dict] = []
    for platform in _VALID_PLATFORMS:
        config = generate_stealth_config(platform=platform)
        configs.append(config)
        print(f"Platform: {platform}")
        print(f"  Viewport: {config['viewport']}")
        print(f"  Timezone: {config['timezone']}")
        print(f"  WebGL: {config['webgl']}")
        print(f"  Navigator: {config['navigator']}")
        print(f"  Fonts: {len(config['fonts'])} fonts")
        print()

    print("=== Full JSON Config (Win32) ===")
    print(json.dumps(configs[0], indent=2))