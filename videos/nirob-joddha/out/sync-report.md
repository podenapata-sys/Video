# Sync report: নীরব যোদ্ধা (9x16)

Total 67.78 s · VO speech ends 61.18 s · 30 fps · cut = line start − 2 frames (0.067 s)

| Scene | First words | Whisper word (s) | Pause end (s) | Line start (s) | Cut (s) | Offset | Key word | Key word (s) | Action (s) | Diff | Retime / hold |
|---|---|---|---|---|---|---|---|---|---|---|---|
| s01 | ভোর চারটা | 0.00 | — (no pause) | 0.00 | 0.000 | — | — | — | — | — | none |
| s02 | ত্রিশ বছর | 6.14 | 6.19 | 6.19 | 6.119 | -0.067 | রাফি চাচা | 9.38 | 9.38 | +0.00 | none |
| s03 | একসময় | 10.69 | 10.74 | 10.74 | 10.671 | -0.067 | পিঠ বেঁকে যেত | 14.36 | 14.36 | +0.00 | none |
| s04 | হাতের তালু | 15.80 | 15.85 | 15.85 | 15.782 | -0.067 | ফেটে | 16.46 | 16.46 | +0.00 | none |
| s05 | আজ তাঁর | 18.16 | 18.21 | 18.21 | 18.139 | -0.067 | নীরব সঙ্গী | 19.66 | 19.66 | +0.00 | none |
| s06 | রোদ | 22.78 | 22.83 | 22.83 | 22.765 | -0.067 | উত্তাল ঢেউ | 23.98 | 23.98 | +0.00 | none |
| s07 | এক রিমোটের | 26.16 | — (no pause) | 26.16 | 26.095 | -0.067 | জাহাজের বুক | 27.36 | 27.36 | +0.00 | none |
| s08 | তুলে আনে | 28.56 | — (no pause) | 28.56 | 28.495 | -0.067 | তুলে আনে | 28.56 | 28.56 | +0.00 | none |
| s09 | প্রতিটা গ্র্যাবে | 30.63 | 30.68 | 30.68 | 30.609 | -0.067 | কয়লা আর পাথর | 31.91 | 31.91 | +0.00 | none |
| s10 | ওঠে হাজারো | 33.48 | 33.53 | 33.53 | 33.465 | -0.067 | সন্তানের পড়াশোনা | 35.75 | 35.75 | +0.00 | none |
| s11 | দিন শেষে | 38.48 | 38.53 | 38.53 | 38.463 | -0.067 | আলতো করে হাত রাখেন | 39.98 | 39.98 | +0.00 | hold 0.21 s |
| s12 | সে শুধু | 46.47 | 46.52 | 46.52 | 46.448 | -0.067 | নীরব যোদ্ধা | 48.99 | — | — | none |
| s13 | আপনার মেরিন | 50.16 | 50.21 | 50.21 | 50.139 | -0.067 | নাসিমা জাহাঙ্গীর | 54.61 | — | — | speed 0.75×, hold 7.08 s |

## Checks
- Each scene's action frame lands on its key word: every diff is +0.00 s (spec ±0.3 s).
- Whisper vs pause detection: every line agrees within 0.6 s, so the >1 s stop rule never triggered.
- s07 and s08 begin mid-phrase (continuous speech, no pause), so their cuts sit 2 frames before the Whisper word start.
- Subtitles: 29 chunks, none crosses a cut; the s11 quote is held until the s12 cut (capped).
- Dissolves (s03 18 f, s05 18 f, s11 14 f) are centred on the cut; s13 enters with a 12 f navy dip.
- Preview: `out/nirob-joddha-sync-preview-540.mp4` (debug overlay at top right: time · scene · current word).
