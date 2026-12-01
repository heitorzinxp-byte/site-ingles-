---
name: Bora, bicho!
description: A personal daily English course whose home is a community radio station at dusk.
colors:
  amber: "#ffc44d"
  amber-ink: "#2a1d00"
  onair-red: "#ff5a4e"
  night: "#1c1f4a"
  night-2: "#262a63"
  dusk: "#4a3a7a"
  panel-night: "#2f2b6b"
  panel-night-hover: "#38337c"
  face-well: "#33377a"
  moon-text: "#f3f0ff"
  lavender-muted: "#bdb8e3"
  hairline: "rgba(243, 240, 255, 0.12)"
  azul-colonial: "#2f62b8"
  rosa-upper: "#f3a9bd"
  ochre-slab: "#f0b43a"
  floor-wood: "#b9814f"
  window-amber: "#ffd56b"
typography:
  display:
    fontFamily: "Bungee, sans-serif"
    fontSize: "clamp(26px, 2.6vw, 36px)"
    fontWeight: 400
    lineHeight: 1
    letterSpacing: "0.01em"
  title:
    fontFamily: "Bungee, sans-serif"
    fontSize: "19px"
    fontWeight: 400
    lineHeight: 1.15
  headline:
    fontFamily: "Atkinson Hyperlegible, system-ui, sans-serif"
    fontSize: "21px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "0"
  body-lead:
    fontFamily: "Atkinson Hyperlegible, system-ui, sans-serif"
    fontSize: "19px"
    fontWeight: 400
    lineHeight: 1.4
  body:
    fontFamily: "Atkinson Hyperlegible, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.4
  row-title:
    fontFamily: "Atkinson Hyperlegible, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 700
  label:
    fontFamily: "Atkinson Hyperlegible, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    fontFeature: "tnum"
  button:
    fontFamily: "Atkinson Hyperlegible, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 700
rounded:
  focus: "6px"
  row: "12px"
  card: "16px"
  pill: "999px"
spacing:
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "22px"
  xl: "32px"
  xxl: "40px"
components:
  button-primary:
    backgroundColor: "{colors.amber}"
    textColor: "{colors.amber-ink}"
    typography: "{typography.button}"
    rounded: "{rounded.pill}"
    padding: "10px 18px"
  onair-card:
    backgroundColor: "{colors.panel-night}"
    textColor: "{colors.moon-text}"
    rounded: "{rounded.card}"
    padding: "16px 16px 16px 18px"
  onair-card-hover:
    backgroundColor: "{colors.panel-night-hover}"
  row:
    textColor: "{colors.moon-text}"
    rounded: "{rounded.row}"
    padding: "10px 8px"
  row-where-chip:
    backgroundColor: "transparent"
    textColor: "{colors.lavender-muted}"
    rounded: "{rounded.pill}"
    padding: "8px 10px"
  streak-chip:
    backgroundColor: "rgba(243, 240, 255, 0.08)"
    textColor: "{colors.moon-text}"
    rounded: "{rounded.pill}"
    padding: "6px 12px"
  progress-track:
    backgroundColor: "{colors.hairline}"
    rounded: "{rounded.pill}"
    height: "10px"
  progress-fill:
    backgroundColor: "{colors.amber}"
    rounded: "{rounded.pill}"
---

# Design System: Bora, bicho!

## Overview

**Creative North Star: "Estação Varanda at Dusk"**

The home is the station itself: a cut-away isometric maquette of a two-storey Brazilian corner house that became a community radio, seen at dusk over the bairro. Each room is one character's activity; today's rooms have their lamps on. The world lives in the drawing. Everything beside it is a calm, legible list on the night ground, so an hour of reading stays comfortable.

Density is split on purpose. The maquette is rich (wood floors, checkerboard porch tiles, Copacabana wave pavement, azul colonial and rosa walls with ochre trim, a red beacon on the antenna, the cast standing in their rooms). The panel is sparse: one amber name, one greeting, one bar, one on-air block, two plain lists. Warm amber light is the only accent that signals "go"; a single on-air red signals "live now".

The maquette is generated, not hand-placed: `scripts/station/build.mjs` writes `src/features/home/station.generated.ts` (art, room hit-shapes, actors) from a world model in centimetres. Rooms, lamps and labels are defined there; colour is applied afterwards by CSS material classes, so palette changes never require regenerating the drawing.

**Key Characteristics:**
- Night-indigo ground with a soft dusk glow behind the maquette.
- One accent family: amber for name, primary action, focus and lit state; on-air red only for the live lamp.
- Isometric solids shaded by facing from one base colour per material.
- Bungee for signage and headings, Atkinson Hyperlegible for everything read.
- Linked state between list and drawing: pointing at a row lights and outlines its room.

## Colors

A dusk palette: deep indigo night, warm amber lamplight, and a small set of painted-house materials that only appear inside the maquette.

### Primary
- **Lamplight Amber** (`amber`): the station name, Bento's name tag, the Assistir button, the progress fill, the "see all" link, every focus ring, the hot-room outline and the lamp glow. It means "lit" and "go".
- **Amber Ink** (`amber-ink`): text on amber surfaces (the primary button, text selection). Never used on the night ground.

### Secondary
- **On-Air Red** (`onair-red`): the pulsing lamp in the on-air block and the beacon on the antenna. Reserved for "live today"; never a button fill, never an error colour.

### Tertiary (maquette materials only)
- **Azul Colonial** (`azul-colonial`): ground-floor outer walls.
- **Rosa** (`rosa-upper`): upper-floor inner walls (with a deeper rosa, #e4859f, on the upper outer wall).
- **Ochre Trim** (`ochre-slab`): the slab between storeys and the trim line.
- **Floor Wood** (`floor-wood`): both floors.
- **Window Amber** (`window-amber`): lit windows.

The maquette carries about forty material base colours (soil, grass, pavement, tiles, furniture, books, piano, water tank, sign). They are scene colours, not interface tokens; they live in `home.css` as `.m-*` classes and must not leak into panel UI.

### Neutral
- **Night** (`night`): page ground and body background.
- **Night Two** (`night-2`) and **Dusk Violet** (`dusk`): the radial glow behind the maquette (dusk at the centre fading to night).
- **Panel Night** (`panel-night`) / **Panel Night Hover** (`panel-night-hover`): the one raised block, the on-air card.
- **Face Well** (`face-well`): the circle behind character faces.
- **Moon Text** (`moon-text`): primary text.
- **Lavender Muted** (`lavender-muted`): host names, notes, progress meta, secondary chips.
- **Hairline** (`hairline`): row dividers, progress track, chip borders.

### Named Rules
**The Lamplight Rule.** Amber means lit or actionable. If something is amber, it is the station's name, a thing you can press, a focus, or a room with something today.

**The One Red Lamp Rule.** On-air red appears once per view, as a light. It never fills a surface.

**The Shade-From-One Rule.** Every maquette material declares one base colour (`--c`); its top face is that colour mixed with 16% white and its side faces darken by facing (6%, 14%, 24%, 34% black, mixed in OKLab). New props get a base colour, never hand-picked face colours.

## Typography

**Display Font:** Bungee (with sans-serif fallback)
**Body Font:** Atkinson Hyperlegible (with system-ui fallback)

**Character:** Bungee is the station's painted signage: blocky, uppercase by design, used only where a sign would be. Atkinson Hyperlegible carries every sentence the owner reads, chosen for a daily hour of reading.

### Hierarchy
- **Display** (Bungee 400, clamp(26px, 2.6vw, 36px), line-height 1, amber): the station name, once per screen.
- **Title** (Bungee 400, 19px, 1.15): the on-air episode title. Also the sign text drawn on the maquette.
- **Headline** (Atkinson 700, 21px): section heads in the panel ("Pra começar", "Depois, você escolhe").
- **Body Lead** (Atkinson 400, 19px, 1.4): Bento's greeting line.
- **Row Title** (Atkinson 700, 17px): activity names in the lists.
- **Body** (Atkinson 400, 16px, 1.4): episode line and running text. Never below 16px for sentences.
- **Label** (Atkinson 400, 15px, tabular numerals): host names, notes, progress meta, streak count (700 in the streak chip).
- **Button** (Atkinson 700, 17px): the primary action; 14px for the small row chips.

### Named Rules
**The Signage Rule.** Bungee is for names on signs (the station, the episode on air). Section heads and anything longer than a title are Atkinson.

**The Reading Floor Rule.** Sentences are 16px or larger; 15px is for labels only.

## Layout

Desktop is a two-column grid: the maquette takes about 1.55 fr on the left, the panel takes the rest (minimum 320px, maximum 540px wide). The maquette is centred and capped at the viewport height so the whole station is visible without scrolling. The panel is a single column with 22px between blocks and 32px top / 40px bottom padding.

At 980px and below the grid collapses to one column: the maquette on top at full width, the panel below centred at up to 640px with a 16px side gutter.

Lists are plain rows, not cards: a 44px face, the text, and a trailing chip, separated by hairlines. Spacing steps observed: 8, 12, 16, 22, 32, 40px.

## Elevation & Depth

Depth belongs to the drawing. The maquette is a solid object: shaded faces, a blurred dark halo under the lot, small blurred shadows under each actor, and additive lamp glows (amber ellipse, 16px blur, screen blend). The interface beside it is flat; the only raised element is the on-air card, which separates by tone (a lighter indigo panel plus a 1px amber border at 35%), not by shadow.

### Shadow Vocabulary
- **Lot halo** (`fill #0b0b24, opacity 0.75, blur 14px, translateY 6px`): under the maquette only.
- **On-air glow** (`box-shadow: 0 2px 10px 1px rgba(255, 90, 78, 0.7)`, pulsing to `0 2px 16px 4px rgba(255, 90, 78, 0.45)` over 2.4s): the live lamp.
- **Amber ring** (`box-shadow: 0 0 0 3px #ffc44d`): Bento's portrait in the greeting.

### Named Rules
**The Light-Not-Lift Rule.** Panel elements never lift on shadows. Emphasis comes from tone and light (amber, glow), the way a lamp makes a room stand out at night.

## Shapes

Round and soft in the panel: pill chips and buttons (999px), a 16px on-air card, 12px row highlights, circular faces. No outlines around blocks; separation is by hairline or tone. The maquette is the opposite: crisp isometric boxes with hairline edges (0.7px, non-scaling) and bevelled slabs, so the station reads as a built object against soft UI.

## Components

### Buttons
- **Shape:** full pill (999px).
- **Primary (Assistir):** Lamplight Amber fill, Amber Ink text, 10px 18px, Atkinson 700 17px. It sits inside the on-air card, which is the link; the card responds as a whole.
- **Row chip (abrir / em construção):** transparent, 1px hairline border, Lavender Muted 14px 700 text, 8px 10px. Hover lifts text to Moon Text and border to Lavender Muted. Focus: 2px amber outline, 2px offset.
- **Text link (Ver todas):** amber 700, underline at 5px offset, 1px thick.

### Chips
- **Streak:** pill, 8% moon wash, 15px 700 tabular numerals, beside the station name.

### Cards / Containers
- **On-air card:** the only card. Panel Night fill, 1px amber border at 35%, 16px radius, three-part grid (red lamp, title and line, Assistir). Hover: Panel Night Hover and full amber border. Focus: 3px amber outline, 3px offset. Hover or focus also lights the studio in the maquette.

### Lists
- **Row:** 44px face well, title over "com <host>", trailing chip. Hairline top border (none on the first). When its room is hot, the row takes an amber wash at 12%.

### Progress
- **Day bar:** 10px pill track in Hairline, amber fill animating width over 600ms (expo-out), with "hoje: N de 60 min" and the record in Label type below.

### Station Maquette (signature)
The generated isometric house. Each room has an invisible hit-shape that is focusable (link for the studio, button for others). Lit rooms (`data-lit`) show their lamp; the hot room (`data-hot`) brightens its lamp by 25% and gets an amber outline with a 10% amber fill; keyboard focus draws a dashed amber outline. Pointing at a list row sets the same hot room, so list and drawing are one control. Lamps fade over 600ms (cubic-bezier(0.16, 1, 0.3, 1)); the beacon and on-air lamp pulse every 2.4s; all of it stops under reduced motion.

## Do's and Don'ts

### Do:
- **Do** keep the world in the maquette and the panel a plain readable list on the night ground.
- **Do** give every new maquette prop a single `--c` base colour and let the shared color-mix shading produce its faces.
- **Do** add new rooms or props in `scripts/station/build.mjs` and regenerate; never hand-edit `station.generated.ts`.
- **Do** use amber for the one primary action, focus rings and lit state, with Amber Ink text on it.
- **Do** link every list row that has a room to that room (hover and focus light it).
- **Do** give every animation a reduced-motion fallback.

### Don't:
- **Don't** use offset block shadows or thick outlined cartoon boxes in this world.
- **Don't** turn the lists into a grid of equal cards or add a streak flame.
- **Don't** set sentences or section heads in Bungee.
- **Don't** use on-air red for anything other than the live lamp and beacon.
- **Don't** pull maquette material colours (rosa, azul, wood) into panel UI.

## Known drift (not yet migrated)

The episode player (`src/features/episode/episode.css`, Lilita One titles on a night-blue stage) and the login page (`/entrar`, `.panel` and `.cartoon-btn` in `src/app/globals.css`) still use the earlier cartoon look: Lilita One and Nunito, 4px ink outlines, 5px offset shadows, sun/mint/coral fills. `globals.css` also still holds the unused styles of the previous home (`.today`, `.greeting`, `.activity`). These are recorded as drift, not as rules for this system; the product brief keeps the player's own look for now.
