# Notater

---

## 1. Grafikk, lyd og musikk

**Verktøy og ressurser**
- Lyd: https://sfxr.me/, https://sfbgames.itch.io/chiptone, Audacity for å konvertere .wav til .ogg
- Pikselkunst: https://lospec.com/palette-list/resurrect-64 (fargepalett)
- Lydopptak og skriptene som bearbeider dem ligger i `assets/sfx/lydopptak/` (`_skript/ferdig.py` lager de ferdige lydene)

**Sprites**
- [x] **Fredrik «fra byen».** Hvit skjorte med ølflekk som henger ute, neongrønt armbånd, rødt slips knyttet rundt hodet og rosa kinn. Lagt inn på alle frames og på armen. Slipshalene slenger i gangframene, opp-framene viser ansiktet med blikket oppover (ikke bakhodet), og pistolen er tegnet om til revolver.
  - [ ] Finpuss for hånd.
  - [ ] Når han sikter oppover, tegnes armen over ansiktet. Tegn armen bak kroppen i den retningen (liten endring i `Player.draw`, avtales med spill-logikk).
- [ ] **Hurt-frame per fiende (#30).** Legg en `hurt.png` i fiendens mappe (samme lerret og plassering som `idle.png`), så brukes den automatisk. Klemte øyne, åpen munn, lent litt bakover. Start med de store: Dressmannen, kollegaen, Dugnadsgeneralen, Vaktmesteren. Vurder å senke `ENEMY_HURT_TINT` når de er på plass.
  - [ ] Rotta (swarm) · [ ] Edderkoppen (fast) · [ ] Dressmannen (shooter) · [ ] Kollegaen (sniper) · [ ] Scouten · [ ] Bodtyven (assassin) · [ ] Muggsoppen (slow) · [ ] Dugnadsgeneralen (brute) · [ ] Oljefyren (tank) · [ ] Vaktmesteren (warden)
- [ ] **Vaktmesteren mer absurd.** Velg retning: A) kjører en enorm gulvvaskemaskin og legger igjen glatte striper (anbefalt), B) borettslagsstyret – tre pensjonister i én frakk som skyter passiv-aggressive lapper, C) rir på en kjempestor rotte, kastes av i fase 2.
- [ ] **Dugnadsgeneralen blir trollmann.** Forslag: rollespilleren som har bodd for lenge i kjelleren – badekåpe, hatt av aluminiumsfolie, skumgummistav, kaster en sky av terninger. (Logikken står under 2.)
- [ ] **Våpen med to hender.** Tegn våpen med to små hender på i stedet for hele armer, og flytt rotasjonspunktet til midt i kroppen. Først kollegaens rifle. (Systemet står under 2.)

**Musikk**
- [x] Menysang: `assets/music/meny.ogg` (takt 1–8 med korhale) spilles i hovedmenyen. Bassintroen er spart som `meny-intro-ubrukt.ogg`; gi den navnet `meny-intro.ogg`, så spilles den automatisk først.
- [ ] Ny musikk til kjelleren (de gamle filene er slettet med vilje).

**Nedlastede lyder (Pixabay, 22.–24.12.)** bearbeides av `lydopptak/_skript/nedlastet.py`. Pixabay-lisensen: gratis i spill, også kommersielt, uten krav om kreditering; lydene kan ikke selges videre som de er.
- [x] Lagt inn og koblet: revolver (skudd og omlading; `reload_in.ogg` er med vilje stille, siden koden alltid spiller den), snikskytterskudd, dash, dører (smeller igjen / låses opp), kiste, powerups (felles + egen per type), level-up, belønningskort, etasjebytte, fiende oppdager deg, kule mot vegg.

**Lyd – mangler helt i dag**
- [ ] Våpen til Johanne (maskingevær), Jonathan (hagle) og Leila (snikskytterrifle, mappen `sniper`; bare omlading mangler): `shoot`, `reload_out`, `reload_in` i `assets/sfx/weapons/<våpen>/`
- [ ] Spilleren dør – nye stemmeopptak (et oppgitt sukk/stønn; gryntet ble for «goblin» når det ble senket)
- [ ] Buff som går ut (lite «pfft»)

**Lyd – middels**
- [ ] Kortere varsel-lyd for Muggsoppen og Oljefyren: windupen deres (300/400 ms) er kortere enn lyden (450 ms til smellet)

**Lyd – boss (vent til Vaktmesteren er redesignet)**
- [ ] Intro, overgang til fase 2, kaller på hjelpere, smell etter utfall, svimmel, død

**Lyd – lav prioritet / dropp:** menyklikk, hjerteslag ved lite helse, fottrinn (droppes kanskje).

---

## 2. Spill-logikk og kode

**Feil**
- [x] **Hurt-framen skjuler varselet før slag.** *(Ferdig: hurt-frame bare i `idle`/`walk`, tint alltid.)* `_hurt_visual` erstatter alle frames, også `windup`. Skyter du på en fiende som lader opp, ser du hurt i stedet for windup. Verst for bossen, som aldri stopper opp. Regel: hurt-frame bare i `idle`/`walk`, tint alltid.
- [x] **Dash-lyden peker på feil sted:** *(Ferdig: spiller nå `player/dash`. Lydfila `assets/sfx/player/dash_*.ogg` mangler ennå.)* `sound.play(f"{self.char_name}/dash")` → `Fredrik/dash`. Bør ligge under `player/`.
- [x] **«Rom ryddet» spilles i startrommet.** *(Ferdig: spilles ikke i start- eller belønningsrom.)* Betingelsen i `RoomManager.update` (`!= "reward" or == "start"`) slipper startrommet gjennom.
- [x] **Boss-hjelpere telles to steder (#43).** *(Ferdig: bossen eier grensen alene (`minion_cap()`, `live_minions()`), og den teller bare levende hjelpere, ikke bossen. 6 i fase 1, 9 i fase 2. `World` legger bare inn køen og kaller `adopt_minion`.)* `WardenBoss._try_spawn` teller køen (`pending_spawns`), `World.update` teller alle fiender i rommet (inkl. bossen) via den private `_MINION_CAP`. Samle logikken ett sted, bestem om grensen gjelder bare hjelperne, og test at bossen aldri går over grensen i fase 1 og 2.
- [x] **Kartbokstavene S/C/H gir ingen powerup (#39).** *(Ferdig: `TAG_TO_POWERUP` bruker nå `speed_powerup` osv., som `CHAR_TO_SPAWN`. Samtidig rettet: fiender med egen bokstav (eliterom) dukket opp igjen i ryddede rom.)* Bare brukt til debugging (vanlige rom bruker `P`). Enten rette navnene (`TAG_TO_POWERUP` har `SpeedPowerup` osv., `CHAR_TO_SPAWN` har `speed_powerup` osv.), eller fjerne bokstavene.
- [x] **Bossrom uten dør.** *(Ferdig: `boss_1.txt` manglet dør i øst, så ca. 23 % av bossrommene ble laget uten dør. Test sjekker at alle romtyper kan nås fra alle fire sider.)*

**Nytt**
- [x] **Kameraet følger pekeren litt (#44).** *(Ferdig: `CAMERA_LOOK_FRACTION` 0.2, `CAMERA_LOOK_MAX` 160 px, `CAMERA_LOOK_SMOOTH_MS` 120 i `constants.py`. `screen_to_world` tar nå også med kamerarist.)* Flytt kameramålet 15–25 % mot pekeren, med øvre grense og glatting (lerp med `dt`); konstanter i `constants.py`. Regn fra pekerens skjermposisjon (ellers mater kameraet seg selv). `screen_to_world` må fortsatt treffe, kamerarist skal virke oppå, og kameraet skal ikke drive i pause/belønning/etasjebytte. Test i `tests/core/`.
- [ ] **Trollmannen (Dugnadsgeneralen).** Ny `RangedEnemy` med spredningsskudd på kort hold. Må varsle før han kaster (staven lyser), og prosjektilene bør være tregere enn kuler. Mister windup og slag.
- [ ] **Våpensystem med hender.** Figuren har ett holdepunkt; hvert våpen har bilde, rotasjonspunkt, munning og to grep-punkter; hendene tegnes av koden i figurens hudfarge, så samme våpen virker for alle figurene. `AimArm` har allerede rotasjonspunkt og munning.
- [x] **Hvitt blink ved treff:** *(Ferdig: `ENEMY_HIT_FLASH_MS` 30 ms, gjelder alle fiender og bossen. `ENEMY_HIT_FLASH_COOLDOWN_MS` 340 ms hindrer stroboskop med maskingeværet.)* 1–2 skjermbilder (ca. 30 ms) helt hvitt før hurt-framen. Gir mer «impact».
- [x] **Kamerarist når spilleren blir truffet.** *(Ferdig: `PLAYER_HURT_SHAKE` (6 px, 180 ms), svakere `PLAYER_SHIELD_SHAKE` (3 px, 100 ms) når skjoldet tar alt. En svak rist avbryter ikke bossens slam.)*
- [ ] **BurstEnemy (#29).** Egen fiende for hopp-pause-hopp-bevegelsen (finnes allerede i `MovementMixin`: `burst_move_ms`, `burst_pause_ms`, `burst_jitter`). Startverdier som så bra ut: `speed = 560`, `accel_time_ms = 100`, `burst_move_ms = 280`, `burst_pause_ms = 200`. Åpent: vanlig fiende eller elite? Noe mer enn bevegelse (skade bare ved landing, sjokkbølge)? Hvilke etasjer? Husk registrering (`enemies/__init__.py`, `entities/__init__.py`, `room_manager.py`, ev. kartbokstav), `progression.py` og test.

**Ideer**
- **Finjustere fiendeatferd med evolusjonært søk (#26, utforskende).** La et evolusjonært søk finne verdier for støy, treghet og pauselengde mot en simulert spiller – ML som verktøy for tuning, mens atferden forblir lesbar og din. Åpent: hva er fitness-funksjonen (tid til spilleren, skade, hvor «levende» det ser ut)? Hva gjør den simulerte spilleren?

**Gjennomført (beholdt som referanse):** «naturlig atferd» – treghet (steering), støy i målet, stopp-og-gå, personlige parametre, skyttere med strafing og reaksjon på treff er alle lagt inn. Gange-animasjonen bruker sinus (gait) i stedet for [0, 1, 0, 1].

---

## 3. Spillets design utad (menyer, startskjerm, HUD)

**Bestemt**
- Språk: menyer og knapper på engelsk («Start», «Controls», «Settings», «Quit»). Lengre tekst og navn på gjenstander, figurer osv. på norsk.
- Felles UI-stil for alle menyene (startmeny, pause, game over, belønning): én pikselfont med fri lisens (OFL), faste farger, knapper som ren tekst med markert/umarkert farge og ev. en liten tegnet markør.
- Alle menyer styres med W/S + Enter i tillegg til musa.

**Startmeny**
- [ ] **Ny startmeny.** Inspirasjon: Enter the Gungeon / Castlevania-plakaten. «Resten Ringer 2»-logo øverst, fire knapper i midten, filmatisk bakgrunn med figurene i action og noen fiender ut mot sidene (midten rolig og mørk). Idé: bygningen sett utenfra om natten, ett lys per etasje, Dressmannen kikker frem i en kant.
  - Tegnes i **640×360** (3× på 1080p, 6× på 4K, heltallsskalering; svarte kanter eller utvidet himmel på 16:10).
  - Arbeidsflyt: (1) blokk-mockup av layouten i spillet, (2) Fredrik tegner i Krita, (3) skript skalerer ned og kvantiserer til Resurrect 64 som underlag, (4) Fredrik finjusterer i Aseprite/LibreSprite, (5) kobles inn.
  - [x] Blokk-utkast: `tools/menu_mockup.py` (fullskjerm-forhåndsvisning med W/S/Enter/mus, G = hjelpelinjer; `--png` skriver bildene). Bildene ligger i `docs/design/`: `startmeny_guides_3x.png` (1920×1080, gjennomsiktig) legges som eget lag øverst i Krita.
  - Bakgrunnen i lag (himmel, bygning, figurer, forgrunn) for litt parallakse og små animasjoner. Logoen er egen PNG med gjennomsiktighet (gjenbrukes til app-ikon/README). Knappetekst tegnes av koden.
  - Versjonsnummer i hjørnet, fra release-taggen.
  - Menymusikk og hover/klikk-lyd (grafikk/lyd).
- [x] **Start går rett til figurvalget.** *(Ferdig: startmenyen har START, SETTINGS og QUIT. Figurvalget styres også med A/D, Enter og ESC.)*
- [ ] **Controls-skjerm.** Bilde av tastene og kort om målet med spillet. Ikke endring av taster.
- [x] **Settings-skjerm med volum.** *(Ferdig: musikk og SFX hver for seg, lagres i `settings.json` via `src/core/settings.py`. 50 % er volumet spillet hadde fra før; taket settes med `SFX_MAX_GAIN`/`MUSIC_MAX_GAIN` i `sound_manager.py`.)*
- [ ] **Flere innstillinger.** Vindu/fullskjerm, kamerarist av/på … bestemmes senere.
- [x] **Settings fra pausemenyen.** *(Ferdig: BACK og ESC går tilbake dit du kom fra. Pausemenyen bruker nå tekstknappene med W/S + Enter.)*
- [ ] **W/S + Enter i resten av menyene** (game over, belønning), med samme tekstknapper (`TextMenu` i `ui_helpers.py`).

**Å vurdere**
- [ ] **Skal figurene låses opp?** Alle tilgjengelige fra start, eller låses opp (f.eks. ved å nå en viss etasje, slå bossen, antall runs)? Henger sammen med run tracker under 4.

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
- [x] **Oppdater README (#41).** Skrevet om for spillere: om spillet, nedlasting fra Releases (med SmartScreen/Gatekeeper/chmod), kontroller, figurene, kjente begrensninger, tilbakemelding. «Kjøre fra kildekoden» nederst med `pip install -r requirements.txt` og lenke til `docs/OVERSIKT.md`.
- [ ] **Test release-builden.** `resten-ringer.spec` filtrerer nå bort `assets/sfx/lydopptak/`, men det er ikke prøvd med en ekte build.
- [ ] **Bestem hva som skal i git.** `docs/notes.md` og `docs/OVERSIKT.md` er allerede sporet. `CLAUDE.md` og `tools/make_tiles.py` (regelen `make_tiles.py`) står i `.gitignore`. `assets/sfx/lydopptak/` er ignorert (regelen `lydopptak/`) og skal fortsatt være det.
- [ ] **Oppdateringer.** I dag må spilleren laste ned en ny fil for hver versjon. Lagringsdata overlever (ligger i brukermappen, ikke ved siden av programmet). Alternativer: (a) varsel i menyen om at en ny versjon finnes, via GitHub Releases-API-et (lite kode, trenger nett, sender ingen persondata), (b) legge spillet på itch.io og laste opp med `butler`, så oppdaterer itch-appen automatisk, (c) Steam senere. Forslag: (a) nå, (b) når spillet er klart for flere spillere.

**Lagre data mellom runs**
- Riktig mønster: spillet skriver lagrings-/run-data til operativsystemets standardmappe for brukerdata, helt adskilt fra der den kjørbare filen ligger – f.eks. `%APPDATA%\RestenRinger2\` på Windows, `~/.local/share/RestenRinger2/` på Linux, `~/Library/Application Support/RestenRinger2/` på Mac. Dette gjør så å si alle kommersielle spill og skrivebordsprogrammer, med eller uten PyInstaller.
- Pythons standardbibliotek gir ikke denne stien direkte, så man forgrener enten på `platform.system()` selv eller bruker et lite bibliotek som `platformdirs`. (Løst i `src/core/save_data.py`.)
