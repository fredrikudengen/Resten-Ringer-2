# Notater

---

## 1. Grafikk, lyd og musikk

**Verktøy og ressurser**
- Lyd: https://sfxr.me/, https://sfbgames.itch.io/chiptone, Audacity for å konvertere .wav til .ogg
- Pikselkunst: https://lospec.com/palette-list/resurrect-64 (fargepalett)
- Lydopptak og skriptene som bearbeider dem ligger i `assets/sfx/lydopptak/` (`_skript/ferdig.py` lager de ferdige lydene)

**Sprites**
- [ ] **Hurt-frame per fiende (#30).** Legg en `hurt.png` i fiendens mappe (samme lerret og plassering som `idle.png`), så brukes den automatisk. Klemte øyne, åpen munn, lent litt bakover. Start med de store: Dressmannen, kollegaen, Dugnadsgeneralen, Vaktmesteren. Vurder å senke `ENEMY_HURT_TINT` når de er på plass.
  - [ ] Rotta (swarm) · [ ] Edderkoppen (fast) · [ ] Dressmannen (shooter) · [ ] Kollegaen (sniper) · [ ] Scouten · [ ] Bodtyven (assassin) · [ ] Muggsoppen (slow) · [ ] Dugnadsgeneralen (brute) · [ ] Oljefyren (tank) · [ ] Vaktmesteren (warden)
- [ ] **Vaktmesteren mer absurd.** Velg retning: A) kjører en enorm gulvvaskemaskin og legger igjen glatte striper (anbefalt), B) borettslagsstyret – tre pensjonister i én frakk som skyter passiv-aggressive lapper, C) rir på en kjempestor rotte, kastes av i fase 2.
- [ ] **Dugnadsgeneralen blir trollmann.** Forslag: rollespilleren som har bodd for lenge i kjelleren – badekåpe, hatt av aluminiumsfolie, skumgummistav, kaster en sky av terninger. (Logikken står under 2.)
- [ ] **Våpen med to hender.** Tegn våpen med to små hender på i stedet for hele armer, og flytt rotasjonspunktet til midt i kroppen. Først kollegaens rifle. (Systemet står under 2.)

**Lyd – mangler helt i dag**
- [ ] Våpen til Johanne (maskingevær), Jonathan (hagle) og Leila (snikskytterrifle): `shoot`, `reload_out`, `reload_in` i `assets/sfx/weapons/<våpen>/`
- [ ] Dash (se feilen under 2)
- [ ] Spilleren dør – nye stemmeopptak (et oppgitt sukk/stønn; gryntet ble for «goblin» når det ble senket)
- [ ] Dører som smeller igjen når du går inn, og som låses opp når rommet er ryddet (erstatter `ui/room_cleared`)
- [ ] Powerups: felles «plukk opp» + eget lag per type (helse = slurk, skjold = metallklang, fart = whoosh, angrep = «sching») – erstatter `ui/powerup`
- [ ] Buff som går ut (lite «pfft»)
- [ ] Kiste åpnes (knirk + lite «ding»)

**Lyd – middels**
- [ ] Kule treffer vegg (lite «tikk»)
- [ ] Fiende oppdager deg (kort «!»)
- [ ] Level-up og valg av belønningskort i ny stil (erstatter `ui/level_up`)
- [ ] Etasjebytte (heis som plinger)
- [ ] Kortere varsel-lyd for Muggsoppen og Oljefyren: windupen deres (300/400 ms) er kortere enn lyden (450 ms til smellet)

**Lyd – boss (vent til Vaktmesteren er redesignet)**
- [ ] Intro, overgang til fase 2, kaller på hjelpere, smell etter utfall, svimmel, død

**Lyd – lav prioritet / dropp:** menyklikk, hjerteslag ved lite helse, fottrinn (droppes kanskje).

---

## 2. Spill-logikk og kode

**Feil**
- [ ] **Hurt-framen skjuler varselet før slag.** `_hurt_visual` erstatter alle frames, også `windup`. Skyter du på en fiende som lader opp, ser du hurt i stedet for windup. Verst for bossen, som aldri stopper opp. Regel: hurt-frame bare i `idle`/`walk`, tint alltid.
- [ ] **Dash-lyden peker på feil sted:** `sound.play(f"{self.char_name}/dash")` → `Fredrik/dash`. Bør ligge under `player/`.
- [ ] **«Rom ryddet» spilles i startrommet.** Betingelsen i `RoomManager.update` (`!= "reward" or == "start"`) slipper startrommet gjennom.
- [ ] **Boss-hjelpere telles to steder (#43).** `WardenBoss._try_spawn` teller køen (`pending_spawns`), `World.update` teller alle fiender i rommet (inkl. bossen) via den private `_MINION_CAP`. Samle logikken ett sted, bestem om grensen gjelder bare hjelperne, og test at bossen aldri går over grensen i fase 1 og 2.
- [ ] **Kartbokstavene S/C/H gir ingen powerup (#39).** Bare brukt til debugging (vanlige rom bruker `P`). Enten rette navnene (`TAG_TO_POWERUP` har `SpeedPowerup` osv., `CHAR_TO_SPAWN` har `speed_powerup` osv.), eller fjerne bokstavene.

**Nytt**
- [ ] **Kameraet følger pekeren litt (#44).** Flytt kameramålet 15–25 % mot pekeren, med øvre grense og glatting (lerp med `dt`); konstanter i `constants.py`. Regn fra pekerens skjermposisjon (ellers mater kameraet seg selv). `screen_to_world` må fortsatt treffe, kamerarist skal virke oppå, og kameraet skal ikke drive i pause/belønning/etasjebytte. Test i `tests/core/`.
- [ ] **Trollmannen (Dugnadsgeneralen).** Ny `RangedEnemy` med spredningsskudd på kort hold. Må varsle før han kaster (staven lyser), og prosjektilene bør være tregere enn kuler. Mister windup og slag.
- [ ] **Våpensystem med hender.** Figuren har ett holdepunkt; hvert våpen har bilde, rotasjonspunkt, munning og to grep-punkter; hendene tegnes av koden i figurens hudfarge, så samme våpen virker for alle figurene. `AimArm` har allerede rotasjonspunkt og munning.
- [ ] **Hvitt blink ved treff:** 1–2 skjermbilder (ca. 30 ms) helt hvitt før hurt-framen. Gir mer «impact».
- [ ] **Kamerarist når spilleren blir truffet.**
- [ ] **BurstEnemy (#29).** Egen fiende for hopp-pause-hopp-bevegelsen (finnes allerede i `MovementMixin`: `burst_move_ms`, `burst_pause_ms`, `burst_jitter`). Startverdier som så bra ut: `speed = 560`, `accel_time_ms = 100`, `burst_move_ms = 280`, `burst_pause_ms = 200`. Åpent: vanlig fiende eller elite? Noe mer enn bevegelse (skade bare ved landing, sjokkbølge)? Hvilke etasjer? Husk registrering (`enemies/__init__.py`, `entities/__init__.py`, `room_manager.py`, ev. kartbokstav), `progression.py` og test.

**Ideer**
- **Finjustere fiendeatferd med evolusjonært søk (#26, utforskende).** La et evolusjonært søk finne verdier for støy, treghet og pauselengde mot en simulert spiller – ML som verktøy for tuning, mens atferden forblir lesbar og din. Åpent: hva er fitness-funksjonen (tid til spilleren, skade, hvor «levende» det ser ut)? Hva gjør den simulerte spilleren?

**Gjennomført (beholdt som referanse):** «naturlig atferd» – treghet (steering), støy i målet, stopp-og-gå, personlige parametre, skyttere med strafing og reaksjon på treff er alle lagt inn. Gange-animasjonen bruker sinus (gait) i stedet for [0, 1, 0, 1].

---

## 3. Spillets design utad (menyer, startskjerm, HUD)

- Ingen åpne punkter ennå.

---

## 4. Deployment (lagring, bygg, oppsett)

- [ ] **Run tracker (#27).** Lagre et sammendrag av hver run, via `src/core/save_data.py` (`load_json`/`save_json`, aldri egne stier).
  - Åpent: hvilke data (figur, etasje, rom ryddet, drap, nivå, relikvier, varighet, dødsårsak, dato)? Samlet statistikk eller utledet fra historikken? Ta vare på alle eller de siste N? Skal en avbrutt run telle?
  - Forslag: en liten `RunTracker` på `StateMachine`, laget i `start_game()`. Spillkoden melder hendelser til den, og `finish()` skriver sammendraget (f.eks. `runs.json` med et `"version"`-felt) fra `GameOverState.on_enter`. Tester med monkeypatchet datamappe som i `tests/core/test_save_data.py`.
  - Visning av historikk/beste run i menyen kan bli et eget punkt under 3.
- [ ] **App-ikon for nedlastbare builds (#18).**
  - Lag et kvadratisk kildebilde (1024×1024 er trygt), f.eks. «RR2» i oransje pikselfont.
  - Konverter til .ico (Windows) og .icns (Mac) – dette er formater med flere oppløsninger, ikke bare en omdøpt PNG, så det trengs et konverteringsverktøy (gratis nettverktøy eller ImageMagick).
  - Legg til `icon=` i `EXE(...)` i `resten-ringer.spec`, valgt etter `sys.platform`.
  - Sjekk på alle tre CI-maskinene (bare to av tre OS bruker ikon).
- [ ] **Oppdater README (#41).** Endre README fra spilltesting til release versjon (informasjon om spillet, ikke hvordan man endrer koden). Utdaterte stier (`entities/floor/...` → `src/rooms/...`), «kjente begrensninger» sier at spillet ikke har lyd eller sprites, installasjon bør være `pip install -r requirements.txt`. Kan lenke til `docs/OVERSIKT.md` for kartet over koden. 
- [ ] **Test release-builden.** `resten-ringer.spec` filtrerer nå bort `assets/sfx/lydopptak/`, men det er ikke prøvd med en ekte build.
- [ ] **Bestem hva som skal i git.** `docs/notes.md`, `docs/OVERSIKT.md`, `tools/make_tiles.py` og `CLAUDE.md` står i `.gitignore`, og `assets/sfx/lydopptak/` er verken sporet eller ignorert.

**Lagre data mellom runs**
- Riktig mønster: spillet skriver lagrings-/run-data til operativsystemets standardmappe for brukerdata, helt adskilt fra der den kjørbare filen ligger – f.eks. `%APPDATA%\RestenRinger2\` på Windows, `~/.local/share/RestenRinger2/` på Linux, `~/Library/Application Support/RestenRinger2/` på Mac. Dette gjør så å si alle kommersielle spill og skrivebordsprogrammer, med eller uten PyInstaller.
- Pythons standardbibliotek gir ikke denne stien direkte, så man forgrener enten på `platform.system()` selv eller bruker et lite bibliotek som `platformdirs`. (Løst i `src/core/save_data.py`.)
