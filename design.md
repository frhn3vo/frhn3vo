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
2. Contact buttons: LinkedIn, Email, WhatsApp.
3. About me: short story and three bullet points.
4. Now building: one card for the current project.
5. Toolkit: one picture of the tools.
6. Contributions snake: GitHub Action that makes a snake picture.

## Placeholders
- YOUR_GITHUB_USERNAME_HERE
- YOUR_DISPLAY_NAME_HERE
- YOUR_LINKEDIN_URL_HERE
- YOUR_EMAIL_HERE
- YOUR_WHATSAPP_LINK_HERE
- YOUR_PROJECT_LINK_HERE
- YOUR_PROJECT_NAME_HERE (card)
- YOUR_PROJECT_DESCRIPTION_HERE (card)
- YOUR_SHORT_STORY_HERE (About me)
- YOUR_FIRST_POINT_HERE, YOUR_SECOND_POINT_HERE, YOUR_THIRD_POINT_HERE (About me)
- YOUR_TOOL_1_HERE to YOUR_TOOL_8_HERE (Toolkit, also in the README alt text)

## Status
- [x] Step 1: Make the repo named exactly like the username (check it is public)
- [x] Step 2: Banner
- [x] Step 3: Contact buttons
- [x] Step 4: About me and Now building
- [x] Step 5: Toolkit
- [x] Step 6: Contributions snake

## Notes
- WhatsApp link shows the phone number in public. Decide before going live.
- Contact buttons are shields.io badges (no local file). Shields picks the text colour, so buttons are green with dark text.
- Snake: `.github/workflows/snake.yml` (Platane/snk) runs daily or by hand and pushes `snake.svg` to the `output` branch. The Action finds the username itself; only the README link needs `YOUR_GITHUB_USERNAME_HERE` replaced. Run it once by hand after the first push.
- Snake cells are greys (#2B2B2B to #D9D9D9); only the snake is green.

## Parked ideas
- (none yet)
