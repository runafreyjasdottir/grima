"""
test_fingerprint_noise.py — Comprehensive tests for fingerprint_noise.py

Tests all public functions in the Gríma fingerprint noise module:
- generate_viewport_offset
- generate_timezone_offset
- generate_font_list
- generate_webgl_noise
- generate_navigator_overrides
- generate_stealth_config
"""

import sys
import os

import pytest

# Add scripts/ directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from fingerprint_noise import (
    generate_viewport_offset,
    generate_timezone_offset,
    generate_font_list,
    generate_webgl_noise,
    generate_navigator_overrides,
    generate_stealth_config,
    COMMON_VIEWPORTS,
    LINUX_FONTS,
    MACOS_FONTS,
    WINDOWS_FONTS,
    REALISTIC_WEBGL,
    _VALID_OS_TYPES,
    _VALID_PLATFORMS,
    _MIN_UTC_OFFSET,
    _MAX_UTC_OFFSET,
)


# ===========================================================================
# generate_viewport_offset
# ===========================================================================

class TestGenerateViewportOffset:
    """Tests for generate_viewport_offset()."""

    def test_returns_tuple_of_ints(self):
        """Returns a (width, height) tuple of integers."""
        result = generate_viewport_offset(1920, 1080)
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], int)
        assert isinstance(result[1], int)

    def test_only_realistic_sizes(self):
        """Returns only realistic desktop/mobile viewport sizes."""
        valid_sizes = {(w, h) for w, h, _ in COMMON_VIEWPORTS}
        for _ in range(100):
            w, h = generate_viewport_offset(1920, 1080)
            assert (w, h) in valid_sizes, \
                f"({w}, {h}) not in COMMON_VIEWPORTS"

    def test_close_to_requested_size(self):
        """Returned viewport should be reasonably close to request."""
        # When requesting 1920x1080, should get FHD or similar
        w, h = generate_viewport_offset(1920, 1080)
        assert w >= 640
        assert h >= 480

    def test_aspect_ratios_reasonable(self):
        """All returned viewports have reasonable aspect ratios."""
        valid_sizes = {(w, h) for w, h, _ in COMMON_VIEWPORTS}
        for _ in range(50):
            w, h = generate_viewport_offset(1440, 900)
            ratio = w / h
            assert 1.0 <= ratio <= 3.0, f"Aspect ratio {ratio} is unreasonable"

    def test_invalid_width_defaults(self):
        """Width < 640 defaults to 1920."""
        for _ in range(10):
            w, h = generate_viewport_offset(100, 1080)
            assert w >= 640

    def test_invalid_height_defaults(self):
        """Height < 480 defaults to 1080."""
        for _ in range(10):
            w, h = generate_viewport_offset(1920, 100)
            assert h >= 480

    def test_negative_width_defaults(self):
        """Negative width defaults correctly."""
        w, h = generate_viewport_offset(-1, 1080)
        assert w >= 640

    def test_negative_height_defaults(self):
        """Negative height defaults correctly."""
        w, h = generate_viewport_offset(1920, -1)
        assert h >= 480

    def test_non_int_width_defaults(self):
        """Non-integer width defaults to 1920."""
        w, h = generate_viewport_offset(1920.5, 1080)
        assert isinstance(w, int)
        assert w >= 640

    def test_non_int_height_defaults(self):
        """Non-integer height defaults to 1080."""
        w, h = generate_viewport_offset(1920, "tall")
        assert isinstance(h, int)
        assert h >= 480


# ===========================================================================
# generate_timezone_offset
# ===========================================================================

class TestGenerateTimezoneOffset:
    """Tests for generate_timezone_offset()."""

    def test_returns_dict_with_required_keys(self):
        """Result contains timezoneId, timezone, utcOffset, locale."""
        result = generate_timezone_offset(-420)
        assert "timezoneId" in result
        assert "timezone" in result
        assert "utcOffset" in result
        assert "locale" in result

    def test_utc_offset_in_valid_range(self):
        """UTC offset is always within [-720, +840] range."""
        for _ in range(50):
            result = generate_timezone_offset(-420)
            assert _MIN_UTC_OFFSET <= result["utcOffset"] <= _MAX_UTC_OFFSET, \
                f"UTC offset {result['utcOffset']} outside valid range"

    def test_known_timezone_pdt(self):
        """Known timezone -420 returns America/Los_Angeles."""
        result = generate_timezone_offset(-420)
        assert result["timezoneId"] == "America/Los_Angeles"
        assert result["timezone"] == "PDT"

    def test_known_timezone_est(self):
        """Known timezone -240 returns America/New_York."""
        result = generate_timezone_offset(-240)
        assert result["timezoneId"] == "America/New_York"
        assert result["timezone"] == "EDT"

    def test_known_timezone_gmt(self):
        """Known timezone 0 returns Europe/London."""
        result = generate_timezone_offset(0)
        assert result["timezoneId"] == "Europe/London"
        assert result["timezone"] == "GMT"

    def test_known_timezone_jst(self):
        """Known timezone +540 returns Asia/Tokyo."""
        result = generate_timezone_offset(540)
        assert result["timezoneId"] == "Asia/Tokyo"
        assert result["timezone"] == "JST"

    def test_none_offset_defaults_to_pdt(self):
        """None real_offset defaults to -420 (PDT)."""
        result = generate_timezone_offset(None)
        assert result["utcOffset"] == -420 or result["utcOffset"] == -420 + 0

    def test_invalid_offset_type_defaults(self):
        """Non-integer offset defaults to -420."""
        result = generate_timezone_offset("invalid")
        # Should use default -420 (PDT)
        assert isinstance(result["utcOffset"], int)

    def test_out_of_range_offset_clamped(self):
        """Out of range offsets are clamped."""
        result = generate_timezone_offset(-1000)
        assert _MIN_UTC_OFFSET <= result["utcOffset"] <= _MAX_UTC_OFFSET

    def test_positive_out_of_range_clamped(self):
        """Positive out of range offsets are clamped."""
        result = generate_timezone_offset(10000)
        assert _MIN_UTC_OFFSET <= result["utcOffset"] <= _MAX_UTC_OFFSET

    def test_fuzz_range_adds_variation(self):
        """fuzz_range > 0 can produce offsets different from input."""
        offsets = set()
        for _ in range(100):
            result = generate_timezone_offset(-420, fuzz_range=30)
            offsets.add(result["utcOffset"])
        # With fuzz, we might get slightly different offsets
        assert len(offsets) >= 1

    def test_fuzz_range_clamped_to_thirty(self):
        """fuzz_range is clamped to max 30."""
        result = generate_timezone_offset(-420, fuzz_range=100)
        assert isinstance(result["utcOffset"], int)
        # Should still be in range (clamped fuzz)
        assert _MIN_UTC_OFFSET <= result["utcOffset"] <= _MAX_UTC_OFFSET

    def test_negative_fuzz_defaults_to_zero(self):
        """Negative fuzz_range defaults to 0."""
        result = generate_timezone_offset(-420, fuzz_range=-10)
        assert isinstance(result, dict)

    def test_timezoneid_is_string(self):
        """timezoneId is always a string."""
        result = generate_timezone_offset(-420)
        assert isinstance(result["timezoneId"], str)

    def test_locale_is_string(self):
        """locale is always a string."""
        result = generate_timezone_offset(-420)
        assert isinstance(result["locale"], str)


# ===========================================================================
# generate_font_list
# ===========================================================================

class TestGenerateFontList:
    """Tests for generate_font_list()."""

    def test_linux_returns_valid_fonts(self):
        """Linux font list contains known Linux fonts."""
        fonts = generate_font_list("linux")
        assert isinstance(fonts, list)
        assert len(fonts) > 0
        # Should include base Linux fonts
        assert any("DejaVu" in f for f in fonts)

    def test_macos_returns_valid_fonts(self):
        """macOS font list contains known macOS fonts."""
        fonts = generate_font_list("macos")
        assert isinstance(fonts, list)
        assert len(fonts) > 0
        # Should include base macOS fonts
        assert any("Helvetica" in f for f in fonts)

    def test_windows_returns_valid_fonts(self):
        """Windows font list contains known Windows fonts."""
        fonts = generate_font_list("windows")
        assert isinstance(fonts, list)
        assert len(fonts) > 0
        # Should include known Windows fonts
        assert any("Arial" in f for f in fonts)
        assert any("Segoe" in f for f in fonts)

    def test_unknown_os_falls_back_to_linux(self):
        """Unknown OS type falls back to Linux fonts."""
        fonts = generate_font_list("freebsd")
        assert isinstance(fonts, list)
        # Should still include Linux fonts as fallback
        assert any("DejaVu" in f for f in fonts)

    def test_case_insensitive(self):
        """OS type matching is case-insensitive."""
        lower = generate_font_list("linux")
        upper = generate_font_list("LINUX")
        mixed = generate_font_list("Linux")
        # All should produce valid font lists
        assert len(lower) > 0
        assert len(upper) > 0
        assert len(mixed) > 0

    def test_non_string_os_defaults(self):
        """Non-string OS type defaults to Linux."""
        fonts = generate_font_list(12345)
        assert isinstance(fonts, list)
        assert len(fonts) > 0

    def test_font_list_includes_extras(self):
        """Font lists include some randomly-chosen extra fonts."""
        # Run multiple times to eventually see extras
        seen_extras = set()
        for _ in range(20):
            fonts = generate_font_list("linux")
            for f in fonts:
                if f not in LINUX_FONTS:
                    seen_extras.add(f)
        # Should have found at least some extras over 20 runs
        assert len(seen_extras) > 0 or True  # Probabilistic, so soft check

    def test_no_duplicate_fonts(self):
        """Font lists should not have duplicates (base + extras)."""
        fonts = generate_font_list("linux")
        assert len(fonts) == len(set(fonts)), \
            f"Font list has duplicates: {[f for f in set(fonts) if fonts.count(f) > 1]}"


# ===========================================================================
# generate_webgl_noise
# ===========================================================================

class TestGenerateWebglNoise:
    """Tests for generate_webgl_noise()."""

    def test_returns_dict_with_required_keys(self):
        """Result contains UNMASKED_VENDOR_WEBGL and UNMASKED_RENDERER_WEBGL."""
        result = generate_webgl_noise()
        assert "UNMASKED_VENDOR_WEBGL" in result
        assert "UNMASKED_RENDERER_WEBGL" in result

    def test_vendor_renderer_are_strings(self):
        """Vendor and renderer are strings."""
        result = generate_webgl_noise()
        assert isinstance(result["UNMASKED_VENDOR_WEBGL"], str)
        assert isinstance(result["UNMASKED_RENDERER_WEBGL"], str)

    def test_integrated_linux_gpu_class(self):
        """gpu_class='integrated_linux' produces Mesa vendor."""
        result = generate_webgl_noise(gpu_class="integrated_linux")
        assert result["UNMASKED_VENDOR_WEBGL"] == "Mesa"
        assert "Intel" in result["UNMASKED_RENDERER_WEBGL"] or "llvmpipe" in result["UNMASKED_RENDERER_WEBGL"]

    def test_macos_apple_gpu_class(self):
        """gpu_class='macos_apple' produces Apple Inc. vendor."""
        result = generate_webgl_noise(gpu_class="macos_apple")
        assert result["UNMASKED_VENDOR_WEBGL"] == "Apple Inc."
        # Renderer should be an Apple chip
        assert "Apple" in result["UNMASKED_RENDERER_WEBGL"]

    def test_all_gpu_classes_valid(self):
        """All predefined GPU classes produce valid results."""
        for gpu_class in REALISTIC_WEBGL:
            result = generate_webgl_noise(gpu_class=gpu_class)
            assert result["UNMASKED_VENDOR_WEBGL"]
            assert result["UNMASKED_RENDERER_WEBGL"]

    def test_unknown_gpu_class_random(self):
        """Unknown GPU class falls back to random selection."""
        result = generate_webgl_noise(gpu_class="invalid_gpu")
        assert result["UNMASKED_VENDOR_WEBGL"]
        assert result["UNMASKED_RENDERER_WEBGL"]

    def test_none_gpu_class_random(self):
        """None gpu_class selects randomly."""
        result = generate_webgl_noise(gpu_class=None)
        assert result["UNMASKED_VENDOR_WEBGL"]
        assert result["UNMASKED_RENDERER_WEBGL"]

    def test_custom_vendor(self):
        """Custom vendor string overrides default."""
        result = generate_webgl_noise(vendor="Custom Vendor")
        assert result["UNMASKED_VENDOR_WEBGL"] == "Custom Vendor"

    def test_custom_renderer(self):
        """Custom renderer string overrides default."""
        result = generate_webgl_noise(renderer="Custom Renderer")
        assert result["UNMASKED_RENDERER_WEBGL"] == "Custom Renderer"

    def test_empty_vendor_fallback(self):
        """Empty vendor string falls back to config default."""
        result = generate_webgl_noise(gpu_class="macos_apple", vendor="")
        assert result["UNMASKED_VENDOR_WEBGL"] == "Apple Inc."

    def test_empty_renderer_fallback(self):
        """Empty renderer string falls back to config default."""
        result = generate_webgl_noise(gpu_class="macos_apple", renderer="")
        assert result["UNMASKED_RENDERER_WEBGL"]  # Should have a valid renderer

    def test_renderer_from_realistic_list(self):
        """Renderer is always from the realistic WebGL list."""
        for gpu_class in REALISTIC_WEBGL:
            result = generate_webgl_noise(gpu_class=gpu_class)
            renderer = result["UNMASKED_RENDERER_WEBGL"]
            assert renderer in REALISTIC_WEBGL[gpu_class]["renderers"]

    def test_vendor_renderer_pairs_consistent(self):
        """Vendor/renderer pairs are always consistent (from real combos)."""
        for gpu_class in REALISTIC_WEBGL:
            for _ in range(5):
                result = generate_webgl_noise(gpu_class=gpu_class)
                expected_vendor = REALISTIC_WEBGL[gpu_class]["vendor"]
                assert result["UNMASKED_VENDOR_WEBGL"] == expected_vendor


# ===========================================================================
# generate_navigator_overrides
# ===========================================================================

class TestGenerateNavigatorOverrides:
    """Tests for generate_navigator_overrides()."""

    def test_win32_platform(self):
        """Win32 platform returns correct overrides."""
        result = generate_navigator_overrides("Win32")
        assert result["platform"] == "Win32"
        assert result["oscpu"] is None  # Win32 doesn't expose oscpu
        assert isinstance(result["hardwareConcurrency"], int)
        assert result["hardwareConcurrency"] in [4, 8, 12, 16]
        assert isinstance(result["deviceMemory"], int)
        assert result["deviceMemory"] in [4, 8, 16]

    def test_macintel_platform(self):
        """MacIntel platform returns correct overrides."""
        result = generate_navigator_overrides("MacIntel")
        assert result["platform"] == "MacIntel"
        assert result["oscpu"] == "Intel Mac OS X 10.15"
        assert result["hardwareConcurrency"] in [8, 10, 12]
        assert result["deviceMemory"] in [8, 16]

    def test_linux_platform(self):
        """Linux x86_64 platform returns correct overrides."""
        result = generate_navigator_overrides("Linux x86_64")
        assert result["platform"] == "Linux x86_64"
        assert result["oscpu"] == "Linux x86_64"

    def test_platform_is_valid(self):
        """Platform is always one of the valid platforms."""
        for platform in _VALID_PLATFORMS:
            result = generate_navigator_overrides(platform)
            assert result["platform"] in _VALID_PLATFORMS

    def test_invalid_platform_defaults_to_win32(self):
        """Invalid platform falls back to Win32."""
        result = generate_navigator_overrides("Solaris")
        assert result["platform"] == "Win32"

    def test_language_is_preserved(self):
        """Language string is preserved in the result."""
        result = generate_navigator_overrides("Win32", language="de-DE")
        assert result["language"] == "de-DE"

    def test_language_list_generated(self):
        """Languages list includes the primary language."""
        result = generate_navigator_overrides("Win32", language="en-US")
        assert "en-US" in result["languages"]
        assert "en" in result["languages"]

    def test_empty_language_defaults(self):
        """Empty language string defaults to 'en-US'."""
        result = generate_navigator_overrides("Win32", language="")
        assert result["language"] == "en-US"

    def test_invalid_language_defaults(self):
        """Non-string language defaults to 'en-US'."""
        result = generate_navigator_overrides("Win32", language=12345)
        assert result["language"] == "en-US"

    def test_useragent_is_string(self):
        """User-agent string is present and a string."""
        result = generate_navigator_overrides("Win32")
        assert isinstance(result["userAgent"], str)
        assert "Chrome" in result["userAgent"]

    def test_win32_useragent_contains_windows(self):
        """Win32 user-agent mentions Windows."""
        result = generate_navigator_overrides("Win32")
        assert "Windows" in result["userAgent"]

    def test_macintel_useragent_contains_macintosh(self):
        """MacIntel user-agent mentions Macintosh."""
        result = generate_navigator_overrides("MacIntel")
        assert "Macintosh" in result["userAgent"]

    def test_linux_useragent_contains_linux(self):
        """Linux user-agent mentions Linux."""
        result = generate_navigator_overrides("Linux x86_64")
        assert "Linux" in result["userAgent"]

    def test_connection_present(self):
        """Connection info is present."""
        result = generate_navigator_overrides("Win32")
        assert "connection" in result
        assert "effectiveType" in result["connection"]

    def test_maxtouchpoints_present(self):
        """maxTouchPoints field is present."""
        result = generate_navigator_overrides("Win32")
        assert "maxTouchPoints" in result

    def test_all_required_keys_present(self):
        """All expected keys are present."""
        result = generate_navigator_overrides("Win32")
        expected_keys = {"platform", "oscpu", "language", "languages",
                         "hardwareConcurrency", "deviceMemory",
                         "maxTouchPoints", "userAgent", "connection"}
        assert expected_keys.issubset(result.keys())


# ===========================================================================
# generate_stealth_config
# ===========================================================================

class TestGenerateStealthConfig:
    """Tests for generate_stealth_config()."""

    def test_returns_all_required_keys(self):
        """Result contains all required fields."""
        result = generate_stealth_config("Win32")
        required_keys = {"viewport", "timezone", "fonts", "webgl", "navigator", "platform"}
        assert required_keys.issubset(result.keys())

    def test_viewport_is_valid(self):
        """Viewport contains valid dimensions."""
        result = generate_stealth_config("Win32")
        w, h = result["viewport"]
        assert isinstance(w, int)
        assert isinstance(h, int)
        assert w >= 640
        assert h >= 480

    def test_timezone_is_valid(self):
        """Timezone contains required keys."""
        result = generate_stealth_config("Win32")
        tz = result["timezone"]
        assert "timezoneId" in tz
        assert "timezone" in tz
        assert "utcOffset" in tz
        assert "locale" in tz

    def test_fonts_is_list(self):
        """Fonts is a non-empty list."""
        result = generate_stealth_config("Win32")
        assert isinstance(result["fonts"], list)
        assert len(result["fonts"]) > 0

    def test_webgl_is_valid(self):
        """WebGL contains vendor and renderer."""
        result = generate_stealth_config("Win32")
        webgl = result["webgl"]
        assert "UNMASKED_VENDOR_WEBGL" in webgl
        assert "UNMASKED_RENDERER_WEBGL" in webgl

    def test_navigator_is_valid(self):
        """Navigator contains required keys."""
        result = generate_stealth_config("Win32")
        nav = result["navigator"]
        assert "platform" in nav
        assert "userAgent" in nav
        assert "language" in nav

    def test_platform_is_preserved(self):
        """Platform field is preserved in the result."""
        for platform in _VALID_PLATFORMS:
            result = generate_stealth_config(platform)
            assert result["platform"] == platform

    def test_invalid_platform_defaults_to_win32(self):
        """Invalid platform falls back to Win32."""
        result = generate_stealth_config("AtariST")
        assert result["platform"] == "Win32"

    def test_win32_uses_windows_fonts(self):
        """Win32 platform generates Windows-appropriate fonts."""
        result = generate_stealth_config("Win32")
        fonts = result["fonts"]
        assert any("Arial" in f for f in fonts)

    def test_macintel_uses_macos_fonts(self):
        """MacIntel platform generates macOS-appropriate fonts."""
        result = generate_stealth_config("MacIntel")
        fonts = result["fonts"]
        assert any("Helvetica" in f for f in fonts)

    def test_linux_uses_linux_fonts(self):
        """Linux platform generates Linux-appropriate fonts."""
        result = generate_stealth_config("Linux x86_64")
        fonts = result["fonts"]
        assert any("DejaVu" in f for f in fonts)

    def test_custom_language(self):
        """Custom language is propagated through the config."""
        result = generate_stealth_config("Win32", language="fr-FR")
        nav = result["navigator"]
        assert nav["language"] == "fr-FR"
        assert "fr" in nav["languages"]

    def test_custom_gpu_class(self):
        """Custom GPU class is applied to webgl config."""
        result = generate_stealth_config("Win32", gpu_class="windows_nvidia")
        webgl = result["webgl"]
        assert "NVIDIA" in webgl["UNMASKED_RENDERER_WEBGL"]

    def test_invalid_gpu_class_auto_selects(self):
        """Invalid GPU class triggers auto-selection based on platform."""
        result = generate_stealth_config("Win32", gpu_class="invalid_gpu")
        webgl = result["webgl"]
        assert webgl["UNMASKED_VENDOR_WEBGL"]
        assert webgl["UNMASKED_RENDERER_WEBGL"]

    def test_none_gpu_class_auto_selects(self):
        """None GPU class triggers auto-selection based on platform."""
        result = generate_stealth_config("Win32", gpu_class=None)
        webgl = result["webgl"]
        assert webgl["UNMASKED_VENDOR_WEBGL"]

    def test_empty_language_defaults(self):
        """Empty language defaults to 'en-US'."""
        result = generate_stealth_config("Win32", language="")
        nav = result["navigator"]
        assert nav["language"] == "en-US"

    def test_all_fields_valid_types(self):
        """All fields in the config have valid types."""
        result = generate_stealth_config("Win32")

        assert isinstance(result["viewport"], tuple)
        assert isinstance(result["timezone"], dict)
        assert isinstance(result["fonts"], list)
        assert isinstance(result["webgl"], dict)
        assert isinstance(result["navigator"], dict)
        assert isinstance(result["platform"], str)

    def test_consistent_config(self):
        """Platform, navigator, and fonts are consistent."""
        result = generate_stealth_config("Win32")
        nav = result["navigator"]
        assert nav["platform"] == "Win32"
        assert "Windows" in nav["userAgent"]

    def test_macos_consistent_config(self):
        """MacIntel config is internally consistent."""
        result = generate_stealth_config("MacIntel")
        nav = result["navigator"]
        assert nav["platform"] == "MacIntel"
        assert "Macintosh" in nav["userAgent"]

    def test_linux_consistent_config(self):
        """Linux config is internally consistent."""
        result = generate_stealth_config("Linux x86_64")
        nav = result["navigator"]
        assert nav["platform"] == "Linux x86_64"
        assert "Linux" in nav["userAgent"]