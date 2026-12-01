# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

One person, the site's owner (Brazilian, Portuguese speaker, about 4/10 in English). They study almost every day for about an hour, mostly on a computer or a tablet. They can read simple texts and know common words, but cannot build sentences (they lack the "glue": to, the, some, connectors and verb patterns), struggle with pronunciation, and often do not understand English at normal speed. The job: get to consume English-language media in the original (series such as Friends, The Office, Breaking Bad, House; creators such as IShowSpeed and Kai Cenat; R&B and rap such as Giveon, Frank Ocean, SZA, Kendrick Lamar) and understand literally what is said without losing the meaning in translation.

## Product Purpose

A personal daily English course run by a cast of characters. Success is the owner still opening it after months: past platforms "worked" but lost them because the dynamics were always the same and progress was not felt. Success also means hearing and understanding real speech with less and less help.

## Positioning

Lessons arrive as conversations with characters who each own one skill (Bento leads the day; Kennedy asks about Brazil and the owner answers in English; the three brothers tell a story and only one is right; Roxanne trains listening; Lola songs; Kai Lani daily review; Vox pronunciation; Maeve sentence building; Juno reading; Ozzie surprise challenges; Mr. Pemberton grammar). Real media the owner loves feeds the lessons. It is a personal world, not a course catalogue.

## Operating Context

- Daily session of about 60 minutes as a goal, never an obligation: a fixed part (~25 min, chosen by Bento: review + pattern of the day) and a free part (~35 min, three suggestions that rotate daily, any activity can be picked).
- Conversation format (approved): characters message the owner; activities happen inside the chats (audio to transcribe, "which brother got it right?" poll, Kennedy's question answered in English, a phrase broken down literal vs real meaning).
- Computer and tablet first; progress syncs between them. Phone works but is not the focus.
- The owner generates character art in the free ChatGPT (few images a day) and sends it; it is cut out in this repo (scripts/cut_poses.py, AI matting).

## Capabilities and Constraints

- Live: Next.js on Vercel (free), Supabase (free) at https://site-ingles-three.vercel.app; magic-link login for one allowed email; active study-time tracking, streak with one free day off, daily suggestions.
- Zero cost: free tiers only.
- Character animation: level 1 only (idle, pose swaps with squash and stretch, entrances, reactions) using the existing single-pose cutouts. Rigged or Rive-style animation is out of scope for now; do not promise it.
- Interface language Portuguese (Brazil); study content in English.
- Content from series and songs: short excerpts only, official YouTube embeds; full lyrics or transcripts only when the owner brings them.

## Brand Commitments

- Name in use: "Bora, bicho!" (Bento's catchphrase).
- Bento is the star and mascot: charismatic, dramatic, mixes Portuguese and English, never guilt-trips (missing-you is warm, never angry).
- Characters are original cartoon designs with thick outlines and strong signature features (approved sheets in assets-src/).
- The owner explicitly wants: a look that feels unique and alive, not "AI-made" or generic; a 3D appearance across the interface; characters integrated into their surroundings rather than "a png dropped on the page". References they love: Spotify, Brawl Stars, Duolingo's characters, Letterboxd, Pinterest.

## Evidence on Hand

- Approved character art: Bento, Kennedy, Paulo, Mario, Gustavo, Roxanne, Vox, Maeve, Juno, Kai Lani, Ozzie, Lola Reyes, Mr. Pemberton, Static (public/characters/). Eight expressions (welcome, proud, fake-faint, thinking, cheering, missed-you, laughing, wink) exist for Bento, Maeve, Vox, Roxanne, Juno, Lola, Ozzie, Kai and Pemberton. Still without art: Dusty, Grimm, Nova, Tank, Isolde.
- No testimonials, metrics or third-party logos exist; none may be invented.

## Product Principles

1. If the owner stops opening it, it failed, however well made.
2. Every session feels a little different; variety is a requirement.
3. Progress is shown as proof ("you understood 30% of this in March, 75% today"), not points.
4. The characters are the interface: lessons come from someone, never from a form.
5. No guilt, no punishment.

## Accessibility & Inclusion

Comfortable for an hour of reading: body text at 16px or more, strong contrast, every animation with a reduced-motion fallback, and audio exercises always optional (some days the owner cannot speak aloud).
