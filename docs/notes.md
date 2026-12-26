# Notater

---

## 0. Plan for versjonene

**Versjon 1: etasje 1 (kjelleren) helt ferdig.** Et lite, men helt spill med start, slutt og grunn til å spille igjen. Detaljene står i seksjonene under.

Må med:
- [ ] Feilene i seksjon 2 er rettet
- [ ] Hitbokser, slag-range og våpenbalanse (2)
- [ ] En slutt: seiersskjerm etter bossen (3)
- [ ] Nøkkel til bossrommet, flere kart, bedre startrom og bedre powerup-plasseringer (2)
- [ ] Vanskelighet tilpasset én etasje (2)
- [ ] Fredrik, Leila og Johanne er spillbare, med egne sprites og beskrivelser (1, 3). Jonathan vises som låst.
- [ ] Run tracker (4)
- [ ] Litt historie uten NPC-er (3)
- [ ] Nytt design av Vaktmesteren, og så lydene hans (1)
- [ ] Kjellermusikk, spillerens dødslyd og lyder til alle fire våpnene (1)
- [ ] Startmeny, controls-skjerm og pikselfont i alle menyene (3)
- [ ] Fast oppløsning (3)
- [ ] Prøvespilling med 3–5 venner, og testet release-build på alle tre systemene (4)

Lav prioritet, bare hvis det blir tid: passive evner.

Kan vente: feller, teleport, trollmannen, BurstEnemy.

**1.1:** Jonathan med egen sprite. Passive evner til alle, hvis de ikke rakk versjon 1. Flere relikvier (bare fire i dag). BurstEnemy.
**1.2:** NAV-kontoret som etasje 2, med egne fiender, boss, tiles og musikk.
**Senere:** NPC-er, butikk, mer historie, støtte for håndkontroll, de neste etasjene.

**Å huske underveis**
- Rett våpenbytte og klokka i pause tidlig (2). Balanse, passive evner og nye buffs bygger på dem.
- Bestem en ønsket lengde per run, f.eks. 15 minutter, og balanser mot den.
- Under prøvespilling: la dem spille uten hjelp, og noter hvor de dør, hva de misforstår og hvor lang tid de bruker.
- Nye ideer havner under en senere versjon, ikke i versjon 1.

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
- [ ] **Våpen med to hender: valgt B (26.12.).** Begge armene tegnes i arm-PNG-en (ermet til avtrekkeren og ermet til forskjeftet), og den roterer rundt skulderen som i dag. Figurer med tohåndsvåpen tegnes med egne kroppsframes uten den hengende armen. Noen våpen får også sin egen kule-sprite, ikke bare en annen størrelse. (Systemet står under 2.)
  - [ ] Leila: snikskytterarm med begge armer + armløse frames (`side.png`, `idle`, `walk`).
  - [ ] Tegn armer og armløse frames for de andre tohåndsvåpnene (hagle, maskingevær) når figurene deres er tegnet.
  - [ ] Kule-sprites per våpen (snikskytter først).
- [ ] **Sprites til Johanne, Leila og Jonathan.** Johanne og Leila må med i versjon 1, Jonathan kommer i 1.1. I dag bruker alle Fredriks sprite. Bestem størrelsene først: `size` i `character_data.py` styrer også hvor lett figuren er å treffe (Leila 48 px, Johanne 56, Jonathan 80, Fredrik 96).
  - [x] Leila: `side.png` og en revolverarm (`leila/arm/pistol.png`). Skulder (23, 19), pivot (0, 5), munning (16, 1).
  - [ ] Leila: `idle`- og `walk`-frames.
- [ ] **Munningsflamme (tegning).** Liten flamme for spilleren og fiendene. (Logikken står under 2.)

**Tiles**
- [ ] **Nytt design på tiles.**

**Musikk**
- [x] Menysang: `assets/music/meny.ogg` (takt 1–8 med korhale) spilles i hovedmenyen. Bassintroen er spart som `meny-intro-ubrukt.ogg`; gi den navnet `meny-intro.ogg`, så spilles den automatisk først.
- [ ] Ny musikk til kjelleren (de gamle filene er slettet med vilje).

**Nedlastede lyder (Pixabay, 22.–24.12.)** bearbeides av `lydopptak/_skript/nedlastet.py`. Pixabay-lisensen: gratis i spill, også kommersielt, uten krav om kreditering; lydene kan ikke selges videre som de er.
- [x] Lagt inn og koblet: revolver (skudd og omlading; `reload_in.ogg` er med vilje stille, siden koden alltid spiller den), snikskytterskudd, dash, dører (smeller igjen / låses opp), kiste, powerups (felles + egen per type), level-up, belønningskort, etasjebytte, fiende oppdager deg, kule mot vegg.

**Lyd – mangler helt i dag**
- [ ] *(Alle i versjon 1: hagla kan også dukke opp som belønning, selv om Jonathan er låst.)* Våpen til Johanne (maskingevær), Jonathan (hagle) og Leila (snikskytterrifle, mappen `sniper`; bare omlading mangler): `shoot`, `reload_out`, `reload_in` i `assets/sfx/weapons/<våpen>/`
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
- [ ] **Snikskytterkula skader samme fiende flere ganger.** `piercing`-kula gjør skade hver frame den er inni fienden: målt 4 treff på Rotta og 8 på Oljefyren og bossen, altså 120–240 skade per skudd i stedet for 30. Det er derfor den er for sterk, og det avhenger av bildefrekvensen. Hver kule skal treffe hver fiende én gang. Gjøres sammen med våpenbalansen under «Nytt», ellers blir våpenet for svakt.
- [ ] **Våpenbytte mister oppgraderingene.** Skadebonus fra nivåer, belønninger, Glass Kanon og angrepsbuff ligger på våpenet (`gun.damage`), og «+30% Max Ammo» på `gun.max_ammo`. Alt forsvinner ved bytte. Bytter du mens angrepsbuffen er aktiv, trekkes bonusen fra det nye våpenet, som blir varig svekket (målt: maskingevær med 2 i skade i stedet for 10). Legg bonusene på spilleren, og regn ut skaden når det skytes.
- [ ] **Klokka går i pause og på belønningsskjermen.** Alt bruker `pygame.time.get_ticks()`, så omlading blir ferdig, buffs går ut og bossens angrep teller videre. Lag en egen spillklokke som bare går i `PlayingState`.
- [ ] **Adrenalin gir varig fart.** Hvert treff gir +3 fart som aldri går tilbake, fordi `Player.update_relics` aldri kalles. Flere treff innen 2 sekunder må heller ikke stables: `update_relics` trekker bare fra 3 én gang.
- [ ] **Ryddede rom telles på nytt.** `_go_to_next_room` øker `rooms_cleared` hver gang du forlater et kamp- eller eliterom, også et som er ryddet før. Fem turer fram og tilbake ga nivå 3. Tell når rommet blir ryddet.
- [ ] **Våpenet skyter av seg selv.** Slipper du museknappen i pause eller på belønningsskjermen, får ikke `PlayingState` det med seg (`_mouse_held`). Nullstill når staten startes igjen.
- [ ] **Bossen gir verken XP eller drap.** `World.update` tømmer rommet når bossen dør, og hopper over `gain_xp` (300 XP), drapstelleren, relikviene og dødslyden.
- [ ] **Helsebaren skjules på sterke fiender.** `scale_enemy` øker `health`, men ikke `max_health`. En Oljefyr på nivå 10 har 704 HP, men baren vises først under 300.
- [ ] **Egne hitbokser for skade og vegger.** I dag er `rect` lik hele bildet, også den gjennomsiktige lufta: Fredriks synlige kropp (51×90) fyller bare halvparten av boksen (96×96), så kuler treffer selv om de ser ut til å bomme. Boksen er også like bred som en rute (96 px), så han må stå nøyaktig riktig for å komme gjennom åpninger på én rute. Oljefyren (128 px) får ikke plass, men stifinningen kan sende ham dit likevel. Trykk `P` i spillet for å se boksene.
  - `hurtbox` til kuler og slag: litt mindre enn kroppen for spilleren (Fredrik ca. 40×70), omtrent som den synlige kroppen for fiendene.
  - `rect` til vegger, dører og bevegelse: mindre og nederst ved føttene (Fredrik ca. 48×48, Oljefyren under 96, f.eks. 80).
  - Eget rektangel for tegning, så figurene ikke flytter seg på skjermen. `rect` styrer i dag også armen og hva fiendene sikter på. Powerups og kister bør fortsatt bruke hele bildet, så de er lette å plukke opp.
  - Gjøres før slag-range og våpenbalanse, siden begge avhenger av størrelsene.
- [ ] **Større slag-range på fiender.** `attack_range` måles fra senter til senter, så fienden må nesten stå oppå deg: Oljefyren slår innen 85 px, men kroppene berører hverandre allerede ved 112 px (mot Fredrik). Mål fra kant til kant, så det tåler nye størrelser. Gjelder `WindupMeleeMixin`; sjekk Scouten, Bodtyven og bossen også.

**Nytt**
- [x] **Kameraet følger pekeren litt (#44).** *(Ferdig: `CAMERA_LOOK_FRACTION` 0.2, `CAMERA_LOOK_MAX` 160 px, `CAMERA_LOOK_SMOOTH_MS` 120 i `constants.py`. `screen_to_world` tar nå også med kamerarist.)* Flytt kameramålet 15–25 % mot pekeren, med øvre grense og glatting (lerp med `dt`); konstanter i `constants.py`. Regn fra pekerens skjermposisjon (ellers mater kameraet seg selv). `screen_to_world` må fortsatt treffe, kamerarist skal virke oppå, og kameraet skal ikke drive i pause/belønning/etasjebytte. Test i `tests/core/`.
- [ ] **Trollmannen (Dugnadsgeneralen).** Ny `RangedEnemy` med spredningsskudd på kort hold. Må varsle før han kaster (staven lyser), og prosjektilene bør være tregere enn kuler. Mister windup og slag.
- [x] **Arm per figur og våpen (designvalg B, 26.12.).** *(Koden er ferdig: `src/view/player_art.py`. Tegningene som mangler, står under 1.)*
  - **Slik legger du inn en ny arm:** lagre `arm/<våpen>.png`, og legg til en linje under figurens `arms` i `character_data.py` med pivot og munning. Til da brukes pistol-armen. En figur uten `arms` låner alt fra Fredrik.
  - **Kroppsframes** finnes automatisk, så antallet kan endres fritt. Mangler en retning, brukes `side`; mangler `idle/` eller `walk/`, brukes stillbildet.
  - **`tohand/`** brukes først når våpenet også har sin egen arm. Ellers ville figuren fått bare én arm.
  - **Avlang kule:** sett `bullet_sprite` og `bullet_size = (bredde, høyde)` på våpenet, tegnet mot høyre. Treffboksen følger fortsatt `bullet_radius`.
  - Opprinnelig beskrivelse: Erstatter forslaget om hender tegnet av koden. Armen med våpenet er fortsatt én PNG som roteres av `AimArm` rundt skulderen, men den velges ut fra figuren og våpenet. (Tegningene står under 1.)
  - **Navn:** `player/<figur>/arm/<våpen>.png`, der `<våpen>` er `Gun.sound_name` (`pistol`, `shotgun`, `machine_gun`, `sniper`), som for lydene. Filene er allerede flyttet (26.12.): `fredrik/arm/pistol.png` og `leila/arm/pistol.png`.
  - **Skulder per figur** (i `character_data.py`): Fredrik (21, 17), Leila (23, 19).
  - **Pivot og munning per arm** (kildepiksler, y fra toppen): Fredrik/pistol pivot (0, 5), munning **(17, 1)** (var feil: (14, 1)); Leila/pistol pivot (0, 5), munning (16, 1). Leila starter med `SniperRifle`; snikskytterarmen hennes får egne tall når den er tegnet.
  - **Tohåndsvåpen:** et flagg på våpenklassen (f.eks. `two_handed = True` på `SniperRifle`, `Shotgun`, `MachineGun`). Da hentes kroppsframes uten arm fra `player/<figur>/tohand/` (samme oppsett som vanlig: `side.png`, `idle/<retning>/`, `walk/<retning>/`). Mangler mappen, brukes de vanlige framene.
  - **Kule-sprite per våpen:** `Gun.bullet_sprite` finnes allerede, og kula roteres i skuddretningen. Foreslått navn `bullet/<våpen>.png`; avlange kuler kan trenge egen bredde og høyde i stedet for `bullet_radius * 2`.
- [x] **Hvitt blink ved treff:** *(Ferdig: `ENEMY_HIT_FLASH_MS` 30 ms, gjelder alle fiender og bossen. `ENEMY_HIT_FLASH_COOLDOWN_MS` 340 ms hindrer stroboskop med maskingeværet.)* 1–2 skjermbilder (ca. 30 ms) helt hvitt før hurt-framen. Gir mer «impact».
- [x] **Kamerarist når spilleren blir truffet.** *(Ferdig: `PLAYER_HURT_SHAKE` (6 px, 180 ms), svakere `PLAYER_SHIELD_SHAKE` (3 px, 100 ms) når skjoldet tar alt. En svak rist avbryter ikke bossens slam.)*
- [ ] **BurstEnemy (#29).** Egen fiende for hopp-pause-hopp-bevegelsen (finnes allerede i `MovementMixin`: `burst_move_ms`, `burst_pause_ms`, `burst_jitter`). Startverdier som så bra ut: `speed = 560`, `accel_time_ms = 100`, `burst_move_ms = 280`, `burst_pause_ms = 200`. Åpent: vanlig fiende eller elite? Noe mer enn bevegelse (skade bare ved landing, sjokkbølge)? Hvilke etasjer? Husk registrering (`enemies/__init__.py`, `entities/__init__.py`, `room_manager.py`, ev. kartbokstav), `progression.py` og test.
- [ ] **Våpenbalanse.** Sammenlign DPS og juster. I dag, i magasinet / med omlading: pistol 57/46, hagle 80/63 (alle hagl treffer), maskingevær 100/56, snikskytter 25/20 når den treffer én gang per fiende. Snikskytteren trenger mer skade når feilen over er rettet.
  - Nivåer favoriserer raske våpen: hvert nivå gir +4 skade per kule. På nivå 6 gir det maskingeværet 3× skade, hagla 2,7×, pistolen 2× og snikskytteren 1,7×. Bruk prosent i stedet.
- [ ] **Vanskelighet for én etasje.** En etasje har rundt 16 rom, og nivået øker for hvert andre ryddede rom, så nesten alle fiendetypene kan dukke opp allerede i kjelleren. Bestem hvilke fiender som hører til etasje 1, og spar resten til de neste. Bossen skaleres ikke i det hele tatt.
- [ ] **Munningsflamme når spilleren og fiender skyter.** `AimArm` kjenner allerede munningen. (Tegningen står under 1.)
- [ ] **Raskere gange i rom uten fiender.** Gjør tilbaketuren kortere.
- [ ] **Bossrommet krever nøkkel.** I dag ligger bossen alltid 4–6 rom fra start, mens etasjen har rundt 16 rom, så man kan hoppe over det meste. Forslag: nøkkelen ligger i et eliterom (da må hver etasje garantert ha minst ett). Alternativ: døra åpnes etter et visst antall ryddede rom.
- [ ] **Mer varierte powerup-plasseringer.** Marker flere «mulige lokasjoner» i hvert kart og trekk noen av dem. La også antallet variere; i dag gir hvert kart alltid like mange (1–3).
- [ ] **Gå gjennom spawn-sjansen per fiendetype** (`ENEMY_POOL` i `progression.py`). Skyttere kommer først på nivå 4 (etter seks ryddede rom). Scouten er 40 % på nivå 1 og borte på nivå 2.
- [ ] **Flere og bedre kart.** I dag: 11 kamprom, 4 eliterom, 3 belønningsrom, 1 bossrom.
- [ ] **Bedre startrom.** Bare ett i dag, 5×5 ruter. Kan også vise kontrollene.
- [ ] **Feller i rommene?** Start med én type som også skader fiender, så blir den et verktøy for spilleren.
- [ ] **Passiv evne per figur.** Knytt den til spillestilen. Relikviene reagerer allerede på drap, treff og dash (`relics.py`), så det kan gjenbrukes.

**Foreslått rekkefølge:** (1) våpenbytte og klokka i pause, så de andre små feilene, (2) hitbokser, snikskytterfeilen, slag-range og våpenbalanse, (3) munningsflamme og fart i tomme rom, (4) nøkkel til bossen, powerups og vanskelighet for etasje 1, (5) kart og startrom.

**Ideer**
- **Teleport via minimapet?** Løser det samme som raskere gange i tomme rom. Vurder den bare hvis farten ikke er nok.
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

**Slutt og historie (versjon 1)**
- [ ] **Seiersskjerm etter bossen.** I dag kommer du til en «Floor 2» uten musikk, med samme fiender og samme boss, i det uendelige. Vis statistikk fra runnen og en krok til neste etasje, f.eks. en trapp opp mot NAV-kontoret.
- [ ] **Litt historie uten NPC-er.** Kort intro (kidnappet, våkner i kjelleren), lapper på veggene og en sluttreplikk.
- [ ] **Ekte figurbeskrivelser.** Alle fire har «Lorem ipsum» i `character_data.py`.
- [ ] **Game over:** knapp for å prøve igjen med en gang, uten å gå via menyen.

**Skjerm og språk**
- [ ] **Fast oppløsning.** Spillet bruker skjermens egen oppløsning, så en 4K-skjerm viser mer av rommet enn en 1080p-skjerm. Tegn alltid i samme størrelse (f.eks. 1920×1080) og skaler opp.
- [ ] **Samme språk på belønningsskjermen.** I dag blandes «CHOOSE YOUR REWARD», «VÅPEN», «UPGRADE» og «Trykk ESC for å avslå».

**HUD**
- [ ] **Reload-bar over spilleren.** Den finnes nederst i HUD-en (`ui.py`) i dag. Flytt den, så det ikke blir to. Skytterne har allerede en over hodet.

**Å vurdere**
- [ ] **Skal figurene låses opp?** *(Versjon 1: Fredrik, Leila og Johanne er åpne fra start. Jonathan vises som låst til han har egen sprite.)* Alle tilgjengelige fra start, eller låses opp (f.eks. ved å nå en viss etasje, slå bossen, antall runs)? Henger sammen med run tracker under 4.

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
- [ ] **Prøvespilling.** 3–5 venner spiller en build uten hjelp. Noter hvor de dør, hva de misforstår og hvor lang tid en run tar.
- [ ] **Test release-builden.** `resten-ringer.spec` filtrerer nå bort `assets/sfx/lydopptak/`, men det er ikke prøvd med en ekte build.
- [ ] **Bestem hva som skal i git.** `docs/notes.md` og `docs/OVERSIKT.md` er allerede sporet. `CLAUDE.md` og `tools/make_tiles.py` (regelen `make_tiles.py`) står i `.gitignore`. `assets/sfx/lydopptak/` er ignorert (regelen `lydopptak/`) og skal fortsatt være det.
- [ ] **Oppdateringer.** I dag må spilleren laste ned en ny fil for hver versjon. Lagringsdata overlever (ligger i brukermappen, ikke ved siden av programmet). Alternativer: (a) varsel i menyen om at en ny versjon finnes, via GitHub Releases-API-et (lite kode, trenger nett, sender ingen persondata), (b) legge spillet på itch.io og laste opp med `butler`, så oppdaterer itch-appen automatisk, (c) Steam senere. Forslag: (a) nå, (b) når spillet er klart for flere spillere.

**Lagre data mellom runs**
- Riktig mønster: spillet skriver lagrings-/run-data til operativsystemets standardmappe for brukerdata, helt adskilt fra der den kjørbare filen ligger – f.eks. `%APPDATA%\RestenRinger2\` på Windows, `~/.local/share/RestenRinger2/` på Linux, `~/Library/Application Support/RestenRinger2/` på Mac. Dette gjør så å si alle kommersielle spill og skrivebordsprogrammer, med eller uten PyInstaller.
- Pythons standardbibliotek gir ikke denne stien direkte, så man forgrener enten på `platform.system()` selv eller bruker et lite bibliotek som `platformdirs`. (Løst i `src/core/save_data.py`.)
