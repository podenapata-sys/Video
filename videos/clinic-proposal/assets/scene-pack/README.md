# Scene pack — clinic website proposal video

Everything in the 46-second proposal video, as separate images you can animate in CapCut,
After Effects, Canva or Claude Code + HyperFrames.

**Video size:** 1080 × 1920 (vertical), 30 fps.
**Layers are exported at 2×.** In a 1080 × 1920 project, scale them to **50 %** to match the
original video exactly, or keep them larger for zoom-ins.

## Folders

| Folder | What's inside |
|---|---|
| `00-scene-stills/` | One still per scene from the finished video, to use as a reference for layout and timing |
| `01-backgrounds/` | The dark navy background with soft glows and dots, full 1080 × 1920, no text (3 variants) |
| `02-screenshots/` | Raw screenshots: Omega Dental phone pages (Bangla and English), the Omega dashboard (sample data), and the ChamberDesk app on phone and desktop |
| `03-phone-mockups/` | Transparent PNG phones with each screen inside, plus `phone-frame-empty.png` |
| `04-elements/` | Transparent PNGs: search bar, chat bubbles, stamp, chips, notification, dashboard window, ticks, benefit cards, live-demo card, WhatsApp button, logo, watermark |
| `04-elements/solid/` | The see-through "glass" cards again with a solid navy background, for light backgrounds |
| `05-text/` | Every Bangla headline as a transparent PNG |
| `06-source/` | The animation itself (HTML + GSAP), to change and re-render with Claude Code |
| `voiceover-script.md` | Timed Bangla voiceover lines for ElevenLabs |

## Scenes

| # | Time | Scene | Files |
|---|---|---|---|
| 1 | 0–4.8 s | **Hook:** "রোগী এখন ক্লিনিক খোঁজে মোবাইলে।" → search bar types → result cards → "আপনার ক্লিনিক কি এখানে আছে?" | `05-text/s1-*`, `04-elements/s1-*` |
| 2 | 4.8–10 s | **Problem:** "শুধু Facebook পেজ থাকলে…" → 3 chat bubbles pop in → stamp "একই প্রশ্ন — প্রতিদিন" → bottom line | `05-text/s2-*`, `04-elements/s2-*` |
| 3 | 10–15.6 s | **Solution:** headline → phone rises with the Omega home page → live address pill → flips to English → language and mobile chips | `05-text/s3-*`, `03-phone-mockups/omega-home-bn`, `omega-home-en`, `04-elements/s3-*` |
| 4 | 15.6–28.8 s | **Four features**, the phone screen changing each time: 01 treatments → 02 price list → 03 cost calculator → 04 online booking + "নতুন অ্যাপয়েন্টমেন্ট" notification | `05-text/s4-feature-1…4`, `03-phone-mockups/omega-services`, `omega-price-list`, `omega-cost-calculator`, `omega-booking-form`, `04-elements/s4-notification-*` |
| 5 | 29.2–34.8 s | **Owner's dashboard:** browser window + phone + "নমুনা ডেটা" sticker + 3 ticks | `05-text/s5-*`, `04-elements/s5-*`, `03-phone-mockups/omega-dashboard-phone` |
| 6 | 35–40.2 s | **What else they get:** 5 benefit cards slide in | `05-text/s6-headline`, `04-elements/s6-benefit-card-1…5` |
| 7 | 40.4–46 s | **Call to action:** "আপনার ক্লিনিককেও অনলাইনে আনুন" → live demo card → WhatsApp 01632-932249 button (pulsing) → "ফ্রি পরামর্শ" → Future Stack Solutions | `05-text/s7-*`, `04-elements/s7-*`, `logo-mark-stack` |

## Putting your own screen into the empty phone

In `03-phone-mockups/phone-frame-empty.png`, the screen is at **x 256, y 149**, size **940 × 2114 px**,
with **108 px** rounded corners. The top **80 px** is the status bar (time, signal). Place a
phone screenshot below it, at **x 256, y 229, 940 px wide**. Every screenshot in
`02-screenshots/*-phone/` fits that width exactly.

## Look and feel

- **Colours:** background `#0A1222` · mint `#2EE6B6` · teal `#1FB5C9` · amber `#FFB23E` ·
  coral `#FF6B5B` · text `#F3F6FB` · grey text `#9FB0CC`
- **Fonts** (free on Google Fonts): **Hind Siliguri** Bold for Bangla, **Sora** Bold for English and numbers
- **Movement:** things rise 40–80 px while fading in (0.5–0.8 s, ease-out). Bubbles and chips pop
  with a small overshoot. Scenes leave by moving up and fading out in about 0.45 s.

## Tips

- **Use the PNGs in `05-text/` for Bangla text.** Some editors (CapCut in particular) break Bangla
  joined letters such as ক্ল and ন্ত when you type them. The PNGs are always correct.
- White text and the glass cards are made for the dark background. On a light background, use
  `04-elements/solid/`.
- To edit and re-render the video itself, open `06-source/proposal.html` with Claude Code. The
  `render.js` script makes the MP4 (needs Playwright and FFmpeg). `music.js` makes the background
  music, which was generated from scratch, so there are no copyright issues.

## Before posting

- The Omega Dental screenshots are shown with the owner's consent as a reference project. Confirm
  with him that the consent also covers paid ads.
- All dashboard data is sample data ("Sample Patient", "নমুনা রোগী"); no real patients appear.
- The ChamberDesk screenshots show the app's future address (`podenapata-sys.github.io/ChamberDesk/…`),
  which assumes the repo is renamed to ChamberDesk.
