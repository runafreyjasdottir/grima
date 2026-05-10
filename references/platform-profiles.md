# Platform Behavior Profiles — Vörðr (Guardian-Watcher)

Per-platform detection awareness and recommended Gríma tuning parameters.

## How to Use This File

When automating a specific platform, look up its profile here. Adjust Gríma timing parameters based on the `detection_level` and known techniques. Higher detection levels require more conservative (slower, more varied) timing.

## Detection Levels

- **low**: Basic bot detection (rate limiting). Standard Gríma timing sufficient.
- **medium**: Form timing + mouse movement. Use all Gríma primitives.
- **high**: Keystroke biometrics + canvas fingerprint + behavioral analysis. Full Gríma + Camofox recommended.
- **extreme**: Multi-signal + device fingerprint + TLS fingerprint. May require residential proxy + human assist.

---

## Google Services

- **detection_level**: extreme
- **known_techniques**:
  - Keystroke dynamics analysis (timing between keydown/keyup)
  - Canvas fingerprinting
  - navigator.webdriver detection
  - TLS fingerprint (JA3/JA4)
  - reCAPTCHA scoring (v3 invisible)
  - Mouse movement trajectory analysis
  - Device orientation / touch events
  - Browser environment consistency checks
- **timing**:
  - keystroke_median_ms: 90
  - keystroke_sigma: 0.5
  - typo_rate: 0.05
  - pre_submit_pause_s: [5, 10]
- **cursor**:
  - overshoot: true
  - hover_before_click: true
  - jitter_px: 2.0
- **scroll**:
  - read_pause_s: [1.0, 4.0]
  - terms_scroll: true
- **special**:
  - Google OAuth often completely blocked for automated browsers
  - Prefer email/password auth when possible
  - Gmail access via browser automation may work but requires careful timing
  - 2FA requires physical device approval — cannot be automated

## Cloudflare-Protected Sites

- **detection_level**: high
- **known_techniques**:
  - JavaScript challenge execution timing
  - Canvas + WebGL fingerprinting
  - navigator.webdriver detection
  - Challenge page interaction timing
  - Cookie + TLS correlation
- **timing**:
  - keystroke_median_ms: 85
  - keystroke_sigma: 0.45
  - typo_rate: 0.04
  - pre_submit_pause_s: [4, 8]
- **cursor**:
  - overshoot: true
  - hover_before_click: true
  - jitter_px: 1.5
- **scroll**:
  - read_pause_s: [0.8, 3.0]
  - terms_scroll: false
- **special**:
  - Camofox (Firefox-based) bypasses most Cloudflare challenges
  - Challenge pages must be allowed to fully render before interaction
  - DON'T refresh rapidly — each refresh triggers fresh verification

## Financial Services (Banks, Crypto Exchanges)

- **detection_level**: extreme
- **known_techniques**:
  - Device fingerprinting (canvas, WebGL, fonts, plugins)
  - Behavioral biometrics (keystroke timing, mouse dynamics)
  - TLS fingerprinting
  - IP reputation + geo-fencing
  - Session replay analysis
  - Machine learning behavioral scoring
  - Multi-factor authentication required
- **timing**:
  - keystroke_median_ms: 95
  - keystroke_sigma: 0.55
  - typo_rate: 0.06
  - pre_submit_pause_s: [7, 15]
- **cursor**:
  - overshoot: true
  - hover_before_click: true
  - jitter_px: 2.5
- **scroll**:
  - read_pause_s: [2.0, 5.0]
  - terms_scroll: true
- **special**:
  - IMPASSABLE for most automation without residential proxies
  - Consider API access instead of browser automation
  - Behavioral biometrics scoring means timing must be VERY natural
  - Session replay means every action is scrutinized retroactively

## Social Media (Twitter/X, Instagram, TikTok)

- **detection_level**: high
- **known_techniques**:
  - API + browser dual detection
  - Rate limiting on actions
  - Device fingerprinting
  - Account age + activity history scoring
  - Headless browser detection
  - Sudden activity spike detection
- **timing**:
  - keystroke_median_ms: 80
  - keystroke_sigma: 0.4
  - typo_rate: 0.04
  - pre_submit_pause_s: [3, 7]
- **cursor**:
  - overshoot: true
  - hover_before_click: true
  - jitter_px: 1.5
- **scroll**:
  - read_pause_s: [1.0, 4.0]
  - terms_scroll: false
- **special**:
  - Post creation requires ambient noise (scroll feed first)
  - Very strict rate limiting — space actions 30-60 seconds apart
  - New accounts are heavily monitored — warm up gradually

## E-Commerce (Amazon, Shopify Stores)

- **detection_level**: medium
- **known_techniques**:
  - Cart/checkout timing analysis
  - Session fingerprinting
  - Bot detection on high-demand items
  - reCAPTCHA on login
  - Rate limiting on search/add-to-cart
- **timing**:
  - keystroke_median_ms: 75
  - keystroke_sigma: 0.35
  - typo_rate: 0.03
  - pre_submit_pause_s: [3, 6]
- **cursor**:
  - overshoot: true
  - hover_before_click: true
  - jitter_px: 1.0
- **scroll**:
  - read_pause_s: [0.5, 2.5]
  - terms_scroll: false
- **special**:
  - Product pages should be browsed (scrolled) before adding to cart
  - Checkout should include proofreading pauses after each field
  - Shipping/billing form entry should be slower than search

## SaaS / Auth Portals (Auth0, Okta, Clerk)

- **detection_level**: medium
- **known_techniques**:
  - Form timing analysis
  - Rate limiting on auth endpoints
  - Some use reCAPTCHA v3 (invisible score)
  - Session management + cookie fingerprinting
- **timing**:
  - keystroke_median_ms: 80
  - keystroke_sigma: 0.4
  - typo_rate: 0.04
  - pre_submit_pause_s: [3, 7]
- **cursor**:
  - overshoot: true
  - hover_before_click: true
  - jitter_px: 1.5
- **scroll**:
  - read_pause_s: [0.5, 2.0]
  - terms_scroll: false
- **special**:
  - Auth flows are the most common automation target — be extra careful
  - OTP entry timing matters: don't type code instantly
  - Magic link flows need immediate navigation but with page-load pauses

## Chinese Platforms (Tencent, Alibaba, WeChat)

- **detection_level**: extreme
- **known_techniques**:
  - GeeTest slider CAPTCHA
  - Phone verification required for almost everything
  - IP reputation by region (non-CN IPs heavily flagged)
  - WeChat login QR-code required
  - Advanced device fingerprinting
  - Behavioral velocity checking
- **timing**:
  - keystroke_median_ms: 85
  - keystroke_sigma: 0.5
  - typo_rate: 0.04
  - pre_submit_pause_s: [5, 10]
- **cursor**:
  - overshoot: true
  - hover_before_click: true
  - jitter_px: 2.0
- **scroll**:
  - read_pause_s: [1.0, 3.5]
  - terms_scroll: true
- **special**:
  - Phone verification almost always required
  - IP from non-CN region is immediate flag
  - Use Chinese residential proxies if possible
  - Slider CAPTCHAs require grima_drag_path with careful timing

## AI Services (OpenAI, Anthropic, Midjourney)

- **detection_level**: medium
- **known_techniques**:
  - reCAPTCHA on signup
  - Session behavior analysis
  - API key + browser cookie correlation
  - Rate limiting on chat/conversation endpoints
- **timing**:
  - keystroke_median_ms: 80
  - keystroke_sigma: 0.4
  - typo_rate: 0.04
  - pre_submit_pause_s: [3, 6]
- **cursor**:
  - overshoot: true
  - hover_before_click: true
  - jitter_px: 1.5
- **scroll**:
  - read_pause_s: [0.5, 2.5]
  - terms_scroll: true
- **special**:
  - Chat input benefits from ambient noise while composing
  - Don't submit prompts instantly — type, pause, review, then submit

## Generic Low-Security Sites

- **detection_level**: low
- **known_techniques**:
  - Basic rate limiting
  - Simple form validation
  - Optional reCAPTCHA v2
- **timing**:
  - keystroke_median_ms: 65
  - keystroke_sigma: 0.3
  - typo_rate: 0.03
  - pre_submit_pause_s: [2, 4]
- **cursor**:
  - overshoot: false
  - hover_before_click: false
  - jitter_px: 1.0
- **scroll**:
  - read_pause_s: [0.3, 1.0]
  - terms_scroll: false
- **special**:
  - Minimal detection; basic timing is sufficient
  - Still use proofreading pauses — they cost almost nothing
  - Only add typos for forms that reject instant submission