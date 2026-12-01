---
version: 1
slug: "src-features-today-todayscreen-tsx"
primary_target: "src/features/today/TodayScreen.tsx"
related_targets: ["src/features/home"]
---

# Home (tela de início), Estação Varanda

Scope: the daily home at `/`. Mode: operate (the owner opens it every day to start the session).
Audience and job: the owner, evening, computer or tablet, about an hour; sees today's episode, the fixed part chosen by Bento, three free suggestions, streak and minutes, then starts one.
Constraints: keep Bento's greeting, the streak with one free day, the 60 min bar and the three free suggestions plus "see all". Portuguese UI. Episode player keeps its own look.

## Direction contract

THESIS: the home is the station itself, a cut-away isometric maquette of a two-storey Brazilian corner house that became a community radio; each room is a character's activity and the lit rooms are today's. It refuses the category default of a dashboard of equal cards and a streak flame.
OWN-WORLD: dusk over a bairro: night-indigo ground, a house painted azul colonial and rosa with ochre trim, wood floors, checkerboard porch tiles, Copacabana wave pavement, warm amber window light, a red beacon on the antenna. Bungee for station signage and headings, Atkinson Hyperlegible for reading. No offset block shadows, no outlined cartoon boxes.
STORY: the owner sees the station at a glance, understands which rooms are lit today, reads Bento's line, and enters the studio (today's episode) or one lit room.
FIRST VIEWPORT: desktop, the maquette fills the left two thirds on the night ground; the right column holds Bento's greeting, streak and minutes, the "no ar hoje" episode block with the primary Assistir button, then the two fixed activities and three suggestions as a plain list. Phone: maquette on top at full width, list below.
FORM: maquette of the station (candidate 1 of 7, chosen by the owner over the dealt candidate 5, the radio programme grid); seed:a9b171950108f101. Signature interaction: hovering or focusing a list row lights and outlines its room in the maquette, and clicking a room opens its activity.
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
