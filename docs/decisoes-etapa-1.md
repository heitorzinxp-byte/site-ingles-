# Decisões técnicas da Etapa 1

Registro das escolhas feitas durante a construção (para consulta; não precisa ler para usar o site).

## Decisões
- Task 1: Ruling: @types/node bumped to ^22 and @playwright/test pinned 1.63.0 — vitest 5 peer needs it; preinstalled Chromium matches 1.63 — low cost.
- Task 1: Ruling: Playwright webServer readiness URL is "/" not "/entrar" — /entrar does not exist until Task 7 — none.
- Task 1: Ruling: design-taste-frontend skill load deferred to Task 8 (the first real screen) — Task 1 only sets tokens — low.
- Task 2: Ruling: added nextMidnight() export and a rounding-loss test; seconds counted as whole-second boundaries crossed — 1s ticks with jitter would otherwise lose time — none.
- Task 3: Ruling: mood uses todaySeconds (not lastStudyDay===today) to pick PROUD/CHEERING; MISSED_YOU when 3+ days since last study (= two missed days), matching streak reset — consistent with spec 'one day off doesn't punish' — low.
- Task 4: Ruling: roxanne art = approved (user approved her sheet after plan was written) — low.
- Task 5: Ruling: cutter finds poses as connected shapes (labels dropped by height) instead of a fixed grid; no --cols/--rows/--left-label — the sheets have uneven layouts (Roxanne's close-up, row-name column) — low.
- Task 5: Ruling: each pose is masked to its own pixels and cropped to its alpha bbox (+ sliver test) — neighbours leaked into crops — none.
- Task 5: Ruling: Roxanne ships only front + close (her 3/4 and side views touch in the sheet) — none for stage 1.
- Task 5: Ruling: CharacterArt uses plain <img> not next/image — static pre-sized WebP, keeps src testable — negligible.
- Task 5: Ruling: id "brothers" renders Paulo/Mario/Gustavo together at lineup heights; scripts/build_characters.sh regenerates all poses — needed since brothers are one CharacterId — low.
- Task 6: Ruling: getRepo(): Promise<StudyRepo | null> (null = not logged in → route 401) and src/lib/supabase/server.ts created here instead of Task 7 — the route needs it now — none.
- Task 6: Ruling: parseStudyBody extracted (pure, tested) and fake repo caps at 300s like the SQL; route splits merged day totals into ≤300s chunks — found a bug where merged entries >300s lost time — none.
- Task 6: Ruling: dev fake repo is seeded with an 11-day demo streak so the Today screen shows real states — dev only — none.
- Task 6: Ruling: supabaseStudyRepo has no automated test (needs a live database); covered by the Task 9 live check — medium if the SQL has a typo.
- Task 7: Ruling: no src/lib/supabase/browser.ts — nothing in stage 1 needs a browser client (login is a server action) — none.
- Task 7: Ruling: middleware answers 401 (not a redirect) for /api/* without a session, and treats a Supabase outage as logged-out — redirect would break sendBeacon/fetch — low.
- Task 7: Ruling: added e2e "any email gets the same neutral message" — covers not revealing the allowed email — none.
- Task 8: Ruling: design-taste-frontend loaded but its company-site workflow (gate, deals, photos) not applied — it targets marketing sites, this is a logged-in app screen; kept its hover/press, equal edges and no-overflow rules — low.
- Task 8: Ruling: impeccable polish pass skipped in stage 1 — the user reviews the screenshots first; polish when they react — low.
- Task 8: Ruling: card host art is decorative (alt="") via new CharacterArt `decorative` prop — the card text already names the host; avoids duplicate names for screen readers — none.
- Task 8: Ruling: next.config distDir from NEXT_DIST_DIR so the two e2e dev servers stop corrupting one .next; expect timeout 20s for first compile — test infra only — none.
- Task 8: Ruling: cutter also clears enclosed background islands (exact bg colour, ≥150px) — grey patch between Bento's legs — low (a big light-grey costume area could turn transparent).
- Task 8: Ruling: e2e width check runs at 820/1024/1280 and adds a "demo streak shows" check — covers the tablet portrait layout — none.
- Task 9: Ruling: no bash wizard (scripts/colocar-no-ar.sh) — the user has no terminal (uses the Claude app); docs/colocar-no-ar.md + live guidance in chat instead — low.
- Task 9: Ruling: live verification (Step 2) deferred until the user creates the accounts; production build verified locally (next build OK) — medium until done live.
- Final: Ruling: migration 0001 edited in place (not a new 0002) — it has never been run anywhere yet — none.
- Final: Ruling: /entrar became a server page passing ?erro to a client LoginForm — useSearchParams broke the production build — none.
- Final: Ruling: guide corrected: paused free Supabase needs "Restore project" by hand (I had written it wakes by itself) — none.
- Final: Ruling: e2e 'saved session + paused' gets 150s — first dev compile plus two 6s waits exceeded 60s on a cold cache (flaky, not a product bug) — none.

## Pequenos ajustes deixados para depois
- USE_FAKE_DATA would skip auth if ever set in production — guard with NODE_ENV.
- "recorde" computed from last 400 days only.
- greeting/mood fixed at render; a tab open across midnight keeps yesterday's greeting until reload.
- logged-in visitor on /entrar still sees the form.
- scripts/__pycache__ and test-results/.last-run.json committed; .gitignore them.
- a long video without touching anything stops counting after 120s (stage 2, when videos arrive).
- keep-alive job to stop the free Supabase project from pausing (e.g. a daily Vercel cron).

## Revisão final
- Final review: fresh reviewer (opus) — 1 Critical, 6 Important, 7 Minor.
- Final: fixed C1 Supabase asleep treated as logged out — session.test (unreachable cases), gate.test, getUserStatus.test (6s timeout), e2e "saved session + Supabase paused → Hoje offline line" RED→GREEN; login shows "pausado / Restore" for any email (e2e).
- Final: fixed I1 progress frozen after flush — DayProgress.test "keeps counting…after sent" + "after midnight" RED→GREEN.
- Final: fixed I2 beacon dropped unconfirmed time — useActiveTimer.test "hiding the tab sends with keepalive and keeps the batch" RED→GREEN.
- Final: fixed I3 two tabs double-count/overwrite — per-tab keys + stale-tab adoption; useActiveTimer.test "does not take…still open", "picks up…closed, exactly once" RED→GREEN.
- Final: fixed I4 retries double-count — batch ids + add_study_batch (one transaction, dedupe table study_batches); route.test "a resent batch is counted once", fakeStudyRepo.test "same batch twice counts once" RED→GREEN.
- Final: fixed I5 email gate only on login form — classifySession "forbidden" in middleware (sign-out) and getRepo; session.test + gate.test RED→GREEN; guide step 5a turns off sign-ups.
- Final: fixed I6 cross-browser magic link silent — callback → /entrar?erro=link with Bento line; callback route.test + LoginForm.test + e2e RED→GREEN.
- Final: suites — vitest Tests  88 passed, pytest 5/5, e2e 7/7, next build OK, lint clean.
