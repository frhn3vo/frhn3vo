# Design: Profile README

## Goal
A GitHub profile README in a retro terminal style.
It looks like a game menu on an old CRT screen.

## Colours (60-30-10)
| Share | Colour | Hex | Used for |
|---|---|---|---|
| 60% | Near black | #0D0D0D | Banner, cards, backgrounds |
| 30% | Dark grey | #2B2B2B | Dividers, borders, card edges |
| 10% | Neon green | #39FF14 | Buttons and key words only |

- Text colour: light grey #D9D9D9.
- Keep green small.
- Fonts: `monospace` only (system font; GitHub blocks web fonts in SVGs).
- Retro feel comes from pixel blocks and sharp corners.

## Files
- README.md
- assets/banner.svg
- assets/divider.svg
- assets/now-building-card.svg
- assets/toolkit.svg

## The six parts (build in this order)
1. Banner: big picture with name and one line.
2. Contact buttons: LinkedIn, Email, CV.
3. About me: short story and three bullet points.
4. Now building: one card with 3 save slots (one per current project).
5. Toolkit: one picture of the tools.
6. Contributions snake: GitHub Action that makes a snake picture.

## Recruiter update (from v0.8.0)
- Banner shows role and "open to work". CV button replaces WhatsApp. About me leads with the job goal.
- Quest log: work experience and education in plain text (v0.11.0).
- To do: Hall of fame (featured projects), then reorder sections.

## Placeholders
Still to fill:
- YOUR_LINKEDIN_URL_HERE
- YOUR_EMAIL_HERE
- YOUR_CV_LINK_HERE (CV button)
- YOUR_LOCATION_HERE (About me)
- YOUR_PROJECT_LINK_HERE (whole Now building card links here)
- YOUR_PROJECT_1_DESCRIPTION_HERE to YOUR_PROJECT_3_DESCRIPTION_HERE (card)

Filled:
- Username: frhn3vo (v0.6.1)
- Display name: MUHAMMAD FARHAN (v0.7.0)
- About me, project names, toolkit (v0.7.0, from cv-short.md)

## Status
- [x] Step 1: Make the repo named exactly like the username (check it is public)
- [x] Step 2: Banner
- [x] Step 3: Contact buttons
- [x] Step 4: About me and Now building
- [x] Step 5: Toolkit
- [x] Step 6: Contributions snake

## Notes
- WhatsApp button removed in v0.9.0 (recruiters rarely use it; it showed the phone number).
- Contact buttons are shields.io badges (no local file). Shields picks the text colour, so buttons are green with dark text.
- Snake: `.github/workflows/snake.yml` (Platane/snk) runs daily or by hand and pushes `snake.svg` to the `output` branch. The Action finds the username itself; the README link uses `frhn3vo` (filled in v0.6.1). Run it once by hand after the first push.
- Card progress bars are hand-set (50% for now): green rect width = blocks x 15.
- Check spelling: "Plinkonometery" (or "Plinkonometry"?).
- Snake cells are greys (#2B2B2B to #D9D9D9); only the snake is green.

## Parked ideas
- (none yet)
