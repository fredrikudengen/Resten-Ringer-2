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
- [ ] Kjellermusikk, spillerens dødslyd og lyder til alle fem våpnene (1)
- [ ] Startmeny, controls-skjerm og pikselfont i alle menyene (3)
- [ ] Fast oppløsning (3)
- [ ] Prøvespilling med 3–5 venner, og testet release-build på alle tre systemene (4)

Lav prioritet, bare hvis det blir tid: passive evner.

Kan vente: feller, teleport, trollmannen, BurstEnemy.

**1.1:** Jonathan med egen sprite. Passive evner til alle, hvis de ikke rakk versjon 1. Flere relikvier (bare fire i dag). BurstEnemy.
**1.2:** NAV-kontoret som etasje 2, med egne fiender, boss, tiles og musikk.
**Senere:** NPC-er, butikk, mer historie, støtte for håndkontroll, de neste etasjene.

**Å huske underveis**
- Rett klokka i pause tidlig (2). Våpenbytte er rettet. Balanse, passive evner og nye buffs bygger på dem.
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
- [x] **Hurt-frame per fiende (#30).** Legg en `hurt.png` i fiendens mappe (samme lerret og plassering som `idle.png`), så brukes den automatisk. Klemte øyne, åpen munn, lent litt bakover. Alle ni vanlige fiender har fått `hurt.png`, finpusset av Fredrik (29.12.). Grunnmuren trenger ingen. Vurder å senke `ENEMY_HURT_TINT` når de er på plass. Hurt-framen trenger en cooldown, se 2.
  - [x] Rotta (swarm) · [x] Edderkoppen (fast) · [x] Dressmannen (shooter) · [x] Kollegaen (sniper) · [x] Scouten · [x] Bodtyven (assassin) · [x] Muggsoppen (slow) · [x] Konspirasjonsteoretikeren (caster) · [x] Oljefyren (tank) · Grunnmuren (warden) trenger ingen
- [x] **Hurt-ansikt for spilleren (29.12.).** Bare ansiktet endres, ikke kroppen: klemte øyne og åpen munn, ikke lent bakover. Overleggene (32×32, bare de endrede pikslene) ligger i `assets/sprites/player/<figur>/hurt/<retning>.png` (29.12.): `fredrik_side/up/down.png` (ansiktet står likt i alle tre, passer også på `tohand/`) og `leila_side/up/down.png` (ansiktet sitter 1 px høyere i `up` og 1 px lavere i `down`; passer også på `tohand/`). Finpusset av Fredrik. Kode under 2.
- [ ] **Ny boss: Grunnmuren (erstatter Vaktmesteren, valgt 27.12.).** Et kompakt monster i mørkeblå dress, rødt slips og hvit skjorte: bred kropp uten hals og digre never. Hodet er en betongblokk med glødende oransje øyne og sprekker. Grå i fase 1 (rødglødende i windup/chase/smash, kjøles ned i recover); rødglødende hele tiden i fase 2, og der har han tatt av seg jakka og slåss i hvit skjorte med røde seler (valgt 28.12.). Lerretet er 64×64 i 3× (192 px, se 2). Fredriks frames ligger i `docs/sprite-utkast/boss/fase1/` (dress) og `utkast_fase2_seler/` (fase 2 med skjorte og seler, finpusset av Fredrik; `fase2/` er den gamle fase 2-versjonen med jakke). Samme plassering og filnavn i begge: `idle`, `walk1–2`, `windup1–6`, `chase1–2`, `smash`, `smash_recover1–2`, `wall_hit1–2`, `dizzy1–5`, `wall_recover`. Avspiller med alle animasjoner og tider: `docs/sprite-utkast/boss/avspiller.html`.
  - [x] Varselet i fase 2: windup er tydelig nok i begge fasene (Fredrik, 28.12.).
  - [x] `dizzy` og `wall_hit` er grå også i fase 2 (veggen slår gløden ut av ham); `wall_recover` gjør ham rød igjen. Begge fasemappene har nå de samme filnavnene (28.12.).
  - [x] Fase 2 skiller seg fra fase 1: jakka av, hvit skjorte og røde seler (28.12.). Utkastene med seler-ermer, slips som pannebånd, ID-kort og revner ble forkastet.
  - [x] Overgang til fase 2 (28.12.): `docs/sprite-utkast/boss/utkast_overgang/0–9.png`, finpusset av Fredrik. Grå med sprekker → hodet og nevene blir røde → brøl med armene i været og gnister → sømmene i jakka gløder → hvitt blink → jakka smuldrer opp i glødende flak → glør faller → idle med seler. Hodet i frame 2–3 er lysere rødt (`#c85f5f`) enn fase 2-rødt (`#9d4848`); vurder om det skal være slik.
  - [ ] Smell-effekten (`docs/sprite-utkast/boss/smell/0–3.png`, 48×24): utkast, sprekkene er for mørke mot gulvet.
  - [ ] Veggtreff-effekten (`docs/sprite-utkast/boss/veggtreff_effekt/0–3.png`, 28×40): utkast, veggen er til høyre på lerretet.
  - [x] Svimmel-overlegg: duer valgt (28.12.), `docs/sprite-utkast/boss/svimmel/duer/0–3.png` (36×16). Stjernene ligger i `svimmel/stjerner/` som reserve.
  - [ ] Røyk der hjelperne dukker opp: utkast `docs/sprite-utkast/effekter/spawn_roeyk/0–4.png` (32×32), kan brukes for alle fiender som spawner.
  - [x] Død (28.12.): `docs/sprite-utkast/boss/utkast_doed/0–5.png`, tegnet av Fredrik med skjorte og seler. Sprekker → hodet smuldrer → kroppen synker sammen i en haug betong → støv → skjorta, slipset og betongbiter blir liggende. `dead.png` i samme mappe er en mørk versjon av frame 5: liket som blir liggende i rommet etter at han er død. (`hurt` trengs ikke: koden blinker hvitt og farger ved treff.)
  - Bossen er satt på pause etter 28.12.: det som ikke er krysset av over, gjenstår.
- [ ] **Ny fiende: konspirasjonsteoretikeren (erstatter Dugnadsgeneralen helt, valgt 26.12.).** Mann, slank som Bodtyven, på samme 32×32-lerret som Dugnadsgeneralen (ingen ny størrelse). Fredriks versjon: stort mørkt skjegg, folihjelm med antenne og lys kule, grønn genser med stor «Q», beige bukse, hvite sko. Ingen stav: i kasteposen holder han begge hendene i været med gule lyn rundt (varselet før angrepet). En due med rødt LED-øye («fugler er ikke ekte») følger ham som pynt; den har egne sprites og tegnes utenfor lerretet hans (se 2). Utkastene ligger i `docs/sprite-utkast/konspirasjonsteoretiker/` (`due_idle`, `due_kast` er Fredriks; `katt_*` er en reserve med en katt med folihatt).
  - [ ] Lysere skjegg eller lys kant, så hodet ikke forsvinner mot gulvet (`#332525` er nesten like mørkt som gulvet). Bytt fargene som er utenfor Resurrect 64.
  - [x] Figuren uten due: `idle`, `walk`, `windup` og `strike` ligger i `assets/sprites/enemy/caster/` (29.12.). `hurt` trengs ikke (koden blinker).
  - [x] Duen ligger i `assets/sprites/enemy/caster/due/` (`sitt/0–1`, `fly/0–3`, `skremt.png`) (29.12.).
- [ ] **Våpen med to hender (endret 29.12.).** Arm-PNG-en har våpenet og begge hendene, og roterer rundt et punkt midt på brystet. Koden tegner ermene fra skuldrene til hendene (se 2). Figurer med tohåndsvåpen tegnes med egne kroppsframes uten armer (`tohand/`). Noen våpen får også sin egen kule-sprite, ikke bare en annen størrelse. (Systemet står under 2.)
  - [ ] Leila: snikskytterarm. Valgt 29.12.: rifla roterer rundt et punkt midt på brystet (17, 21) og tegnes alltid foran kroppen. Pivoten i rifla er (5, 7), 3 px under løpet, så rifla glir til venstre side av hodet når hun sikter opp og til høyre når hun sikter ned. Begge armene tegnes av koden: venstre skulder (12, 19) til avtrekkerhånda (6, 6) og høyre skulder (22, 19) til hånda på forskjeftet (14, 6). Venstre erme går foran kolben, høyre erme bak rifla. Rifla er finpusset av Fredrik og ligger i `assets/sprites/player/leila/arm/sniper.png` (25×8, rifle og begge hender, uten ermer), munning (24, 4). (De forkastede variantene `sniper_A/B/C/D2` ligger i samme mappe.)
  - [x] Leila: armløse frames i `tohand/` (29.12.), nå også `up`/`down` (vanlig og `tohand/`, med `walk/<retning>/0–1`).
  - [x] Fredrik: armløse frames i `tohand/` (`side`/`up`/`down` og `walk/<retning>/0–1`, 29.12.). Skuldrene er (11, 17) og (21, 17). Akse for tohåndsvåpen (16, 19). Snikskytter i `fredrik/arm/sniper.png` (29.12.): samme oppsett som Leilas (25×8, pivot (5, 7), avtrekker (6, 6), forskjefte (14, 6), munning (24, 4)), med hans hudfarge. Ermene hans er hvite: `#ecece6` med skyggestripe `#bec0c6` nederst.
  - [ ] Tegn armer og armløse frames for de andre tohåndsvåpnene (hagle, maskingevær) når figurene deres er tegnet.
  - [ ] Kule-sprites per våpen (snikskytter først).
- [ ] **Sprites til Johanne, Leila og Jonathan.** Johanne og Leila må med i versjon 1, Jonathan kommer i 1.1. I dag bruker alle Fredriks sprite. Alle figurene er bestemt til 96 px, så 32×32-sprites tegnes med nøyaktig 3× (`size` i `character_data.py`, gjort 26.12.).
  - [x] Leila: `side.png` og en revolverarm (`leila/arm/pistol.png`). Skulder (23, 19), pivot (0, 5), munning (16, 1).
  - [x] Leila: `side.png` og `walk/side/0–1`, og uten armer i `tohand/side.png` og `tohand/walk/side/0–1` (29.12.). Skuldrene i den armløse kroppen er (12, 19) og (22, 19).
- [ ] **Munningsflamme (tegning).** Liten flamme for spilleren og fiendene. (Logikken står under 2.)

**Tiles**
- [ ] **Nytt design på tiles.**

**Musikk**
- [x] Menysang: `assets/music/meny.ogg` (takt 1–8 med korhale) spilles i hovedmenyen. Bassintroen er spart som `meny-intro-ubrukt.ogg`; gi den navnet `meny-intro.ogg`, så spilles den automatisk først.
- [ ] Ny musikk til kjelleren (de gamle filene er slettet med vilje).

**Nedlastede lyder (Pixabay, 22.–24.12.)** bearbeides av `lydopptak/_skript/nedlastet.py`. Pixabay-lisensen: gratis i spill, også kommersielt, uten krav om kreditering; lydene kan ikke selges videre som de er.
- [x] Lagt inn og koblet: revolver (skudd og omlading; `reload_in.ogg` er med vilje stille, siden koden alltid spiller den), snikskytterskudd, dash, dører (smeller igjen / låses opp), kiste, powerups (felles + egen per type), level-up, belønningskort, etasjebytte, fiende oppdager deg, kule mot vegg.

**Lyd – mangler helt i dag**
- [ ] *(Alle i versjon 1: hagla kan også dukke opp som belønning, selv om Jonathan er låst.)* Våpen til Johanne (maskinpistol, mappen `machine_pistol`), maskingeværet (`machine_gun`, bare som belønning), Jonathan (hagle) og Leila (snikskytterrifle, mappen `sniper`; bare omlading mangler): `shoot`, `reload_out`, `reload_in` i `assets/sfx/weapons/<våpen>/`
- [ ] Spilleren dør – nye stemmeopptak (et oppgitt sukk/stønn; gryntet ble for «goblin» når det ble senket)
- [ ] Buff som går ut (lite «pfft»)

**Lyd – middels**
- [ ] Kastet til konspirasjonsteoretikeren (`CasterEnemy`): en elektrisk knitring/gnist når han slipper gnistene. Lagres som `assets/sfx/weapons/enemy_cast/shoot.ogg` (eller `shoot_0.ogg`, `shoot_1.ogg` for varianter), så spilles den uten endring i koden. Til da høres bare varselet.
- [ ] Kortere varsel-lyd for Muggsoppen og Oljefyren: windupen deres (300/400 ms) er kortere enn lyden (450 ms til smellet)

**Lyd – boss (Grunnmuren, se Sprites)**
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
- [x] **Våpenbytte mister oppgraderingene.** *(Ferdig: nivå, «+15% Våpen Skade», Glass Kanon, angrepsbuffen og «+30% Max Ammo» ligger på spilleren og følger med til neste våpen. Skaden regnes ut når det skytes, `Player.shot_damage_mult`. Angrepsbuffen gir nå hele +30 %, også på svake våpen.)*
- [ ] **Klokka går i pause og på belønningsskjermen.** Alt bruker `pygame.time.get_ticks()`, så omlading blir ferdig, buffs går ut og bossens angrep teller videre. Lag en egen spillklokke som bare går i `PlayingState`.
- [ ] **Adrenalin gir varig fart.** Hvert treff gir +3 fart som aldri går tilbake, fordi `Player.update_relics` aldri kalles. Flere treff innen 2 sekunder må heller ikke stables: `update_relics` trekker bare fra 3 én gang.
- [ ] **Ryddede rom telles på nytt.** `_go_to_next_room` øker `rooms_cleared` hver gang du forlater et kamp- eller eliterom, også et som er ryddet før. Fem turer fram og tilbake ga nivå 3. Tell når rommet blir ryddet.
- [ ] **Våpenet skyter av seg selv.** Slipper du museknappen i pause eller på belønningsskjermen, får ikke `PlayingState` det med seg (`_mouse_held`). Nullstill når staten startes igjen.
- [ ] **Bossen gir verken XP eller drap.** `World.update` tømmer rommet når bossen dør, og hopper over `gain_xp` (300 XP), drapstelleren, relikviene og dødslyden.
- [ ] **Helsebaren skjules på sterke fiender.** `scale_enemy` øker `health`, men ikke `max_health`. En Oljefyr på nivå 10 har 704 HP, men baren vises først under 300.
- [x] **Egne hitbokser for skade og vegger.** *(Ferdig: `hurt_rect` mot kuler og slag, `wall_rect` mot vegger og dører, begge i `Entity`. `rect` er fortsatt hele bildet. Spilleren: `PLAYER_HURT_BOX` 40×70 og `PLAYER_WALL_BOX` 48×68 i `constants.py`, kan settes per figur med `hurt_box`/`wall_box` i `character_data.py`. Fiendene: `hurt_box`/`wall_box` i klassen. `P` viser dem: rødt = skade, blått = vegger. Oljefyren fant fram i 42 av 90 forsøk på ekte kart før, nå 90 av 90.)*
  - Opprinnelig beskrivelse: Før var `rect` lik hele bildet, også den gjennomsiktige lufta: Fredriks synlige kropp (51×90) fyller bare halvparten av boksen (96×96), så kuler treffer selv om de ser ut til å bomme. Boksen er også like bred som en rute (96 px), så han må stå nøyaktig riktig for å komme gjennom åpninger på én rute. Oljefyren (128 px) får ikke plass, men stifinningen kan sende ham dit likevel. Trykk `P` i spillet for å se boksene.
  - `hurtbox` til kuler og slag: litt mindre enn kroppen for spilleren (Fredrik ca. 40×70), omtrent som den synlige kroppen for fiendene.
  - `rect` til vegger, dører og bevegelse: mindre og nederst ved føttene (Fredrik ca. 48×48, Oljefyren under 96, f.eks. 80).
  - Eget rektangel for tegning, så figurene ikke flytter seg på skjermen. `rect` styrer i dag også armen og hva fiendene sikter på. Powerups og kister bør fortsatt bruke hele bildet, så de er lette å plukke opp.
  - Gjøres før slag-range og våpenbalanse, siden begge avhenger av størrelsene.
  - Gjelder alle figurene nå som alle er 96 px: Leila (før 48) og Johanne (før 56) har fått 3–4 ganger så stort treffområde, og ingen passer lett gjennom åpninger på én rute (målt: 15–27 % kom gjennom på et par sekunder, mot 100 % med en boks på 80 px eller mindre). Et eget mål per figur kan gjøre de raske vanskeligere å treffe uten å endre tegningen.
  - Ett kart har et siderom som bare nås gjennom en slik åpning, og med en fiende inni: `combat_2.txt`, øverst til venstre. Der må du inn, eller lokke fienden ut, for å rydde rommet. Kan også løses ved å gjøre åpningen to ruter bred.
- [ ] **Større slag-range på fiender.** `attack_range` måles fra senter til senter, så fienden må nesten stå oppå deg: Oljefyren slår innen 85 px, men kroppene berører hverandre allerede ved 112 px (mot Fredrik). Mål fra kant til kant, så det tåler nye størrelser. Gjelder `WindupMeleeMixin`; sjekk Scouten, Bodtyven og bossen også.

**Bugs/limitations** (kjente, og latt være med vilje)
- **Grunnmuren kan i teorien dø i fase 1.** Overgangen til fase 2 venter til utfallet og svimmelheten etterpå er over. Et veldig sterkt våpen kan derfor drepe ham før han har skiftet, og da dør han likevel i skjorte og seler, siden `doed/` bare er tegnet for fase 2. Det krever 1000 skade på rundt 3 sekunder. Se på det igjen hvis våpnene blir mye sterkere.

**Nytt**
- [x] **Grunnmuren erstatter Vaktmesteren (WardenBoss).** *(Koden er ferdig 28.12.: `boss_enemies.py`, effektene i `src/view/effect.py`. Treffboksen er 156×141 px og følger kroppen; spriten er 192 px. Bossrommet og dørene er sjekket. Berøring: `contact_damage` 20, høyst hvert 800. ms, også mens han er svimmel. Spilleren blinker nå etter alle treff. Overgangen venter til utfall og svimmelhet er ferdig.)*
  - [x] **Døden:** `fase2/doed/0–5` (250 ms per frame), 300 ms overtoning til `fase2/dead.png`, som blir liggende under alt annet til neste etasje. Belønningsskjermen venter til det er ferdig. Tidene står i `DeathScene` i `src/view/effect.py`.
  - Opprinnelig beskrivelse: Lerret 64×64 i 3×, så `width`/`height` blir 192 (i dag 144). Sjekk at bossrommet og dørene tåler den større figuren, og at hitboksen følger den synlige kroppen. Spritene ligger klare i `assets/sprites/enemy/warden/` (skrevet over 28.12., den gamle Vaktmesteren er borte) med mappenavnene under: fase 1 i roten, fase 2 i `fase2/` (samme navn, bytt bare mappe), overgangen i `overgang/` og effektene i `fx/smell/`, `fx/veggtreff/` og `fx/svimmel/`. Spawn-røyken ligger i `assets/sprites/effects/spawn_roeyk/`. `asset_manager.animations()` hopper over `fase2/` og `fx/`, siden de ikke har PNG-er direkte. Til koden er oppdatert, tegnes den nye 64×64-figuren i den gamle størrelsen (144 px), og bare de animasjonene WardenBoss allerede ber om vises. Døden ligger i `fase2/doed/0–5` (han dør alltid i fase 2).
  - **Det stående slaget (`WindupMeleeMixin`) fjernes (28.12.).** I stedet tar spilleren skade ved å komme borti bossen. Ingen egen animasjon, men tydelig reaksjon hos spilleren (blink + litt knockback). Angrepene er da utfall → smash, og hjelpere.
  - **Animasjoner og tider (28.12.):** `idle.png`; `walk/0–1` (walk1–2, 300 ms per frame); `windup/0–5` (windup1–6, spilles én gang, 250 ms per frame = `_LUNGE_WINDUP` 1500 ms); `lunge/0–1` (chase1–2, loop, 140 ms per frame); når utfallet stopper uten vegg: `strike.png` (smash) 400 ms, `smash_recover/0` 400 ms, `smash_recover/1` 400 ms. Svimmeltiden etter smash blir da 1200 ms, så `_DAZE_DURATION` endres fra 1500 til 1200.
  - **Treffer han veggen:** svimmel i 3000 ms totalt (`_DAZE_DURATION_WALL`, som i dag). Først knockback 20 px på lerretet (60 px i spillet) bort fra veggen over 400 ms, med `wall_hit/0–1` (wall_hit1–2, 200 ms hver); så `dizzy/0–4` (dizzy1–5) i loop, 260 ms per frame, med svimmel-overlegget; til slutt `wall_recover` (400 ms) før han går igjen. Veggtreff-effekten spilles der han traff veggen.
  - **Smell-effekt:** egen sprite `fx/smell/0–3` (48×24), tegnet i verdenen (ikke med bossen) når `strike` starter, 90/120/120/180 ms. Effektens punkt (24, 19) legges på (54, 62) på bossens lerret (speiles med ham). Frame 0 tegnes bak bossen, 1–3 foran. Kan gjenbrukes når han treffer veggen og for andre tunge slag.
  - **Veggtreff-effekt:** egen sprite `fx/veggtreff/0–3` (28×40), tegnet i verdenen ved veggen når han treffer, 150/150/150/100 ms. Effektens punkt (20, 18) (veggflaten, x = 20) legges der hodet/nevene treffer, ca. (58, 26) på bossens lerret i `chase`-framen. Tegnet for en vegg til høyre: speil for vegg til venstre, roter 90° for vegg over/under. Effekten blir stående på veggen; bossen blir slått bakover fra den.
  - **Svimmel-overlegg (duer):** egen sprite `fx/svimmel/0–3` (36×16), loop 130 ms per frame, bare ved veggtreff. Midten nederst på overlegget (18, 15) legges på (33, 15) på bossens lerret, to piksler over toppen av hodet. Følger bossen og speiles med ham.
  - **Røyk når hjelperne spawner:** egen effekt `effects/spawn_roeyk/0–4` (32×32), ca. 90/90/140/120/120 ms, midten nederst (16, 28) på fiendens føtter. Fienden vises først fra frame 2, når skyen er størst. Kan brukes for alle fiender som spawner, ikke bare bossens.
  - **Fasemappene har like filnavn**, så fase 2 bytter bare mappe. Fasen avgjør fargen og klærne, ikke koden.
  - **Overgang til fase 2:** `overgang/0–9`, spilles én gang når bossen går over i fase 2, 250/250/200/200/300/250/120/250/250/250 ms (2320 ms). Bossen er usårbar og står stille hele tiden (Fredrik er enig, 28.12.), og bytter til fase 2-mappen når den er ferdig.
  - **Død:** `fase2/doed/0–5` spilles én gang når han dør. Forslag: 250 ms per frame (1500 ms), endelige tider ikke bestemt. Etterpå blir `fase2/dead.png` liggende i rommet som liket hans: tegnet under alt annet, uten hitboks, og står til spilleren forlater etasjen. Bytt fra frame 5 til `dead.png` med en kort overtoning (ca. 300 ms), siden liket er mørkere.
- [x] **Tohåndsvåpen: akse midt på brystet, begge armene følger våpenet (29.12.).** *(Koden er ferdig: `src/view/two_handed_arm.py`. Snikskytteren er inne for Leila og Fredrik, og Johanne og Jonathan låner Fredriks.)*
  - **Slik legger du inn et nytt:** lagre `arm/<våpen>.png` med bare våpen og hender, og legg til en linje under figurens `arms` i `character_data.py` med `pivot`, `muzzle`, `trigger`, `fore` og `trigger_hand` (ruta rundt avtrekkerhånda). Figuren trenger også `two_handed` (akse, skuldre og ermet: farge, stripe og om stripen er øverst (-1) eller nederst (1)) og en armløs kropp i `tohand/`. Uten `trigger` virker armen som før, rundt skulderen.
  - Opprinnelig beskrivelse: Arm-PNG-en for tohåndsvåpen har bare våpenet og begge hendene, ingen ermer. Den roterer rundt et punkt på kroppen (Leila: (17, 21)), med pivoten et stykke under løpet (Leila/sniper: (5, 7)), så våpenet glir til siden av hodet når hun sikter opp eller ned. Koden tegner begge armene som ermer fra skuldrene til hvert sitt holdepunkt i PNG-en, rotert med våpenet: venstre skulder (12, 19) til avtrekkerhånda (6, 6), høyre skulder (22, 19) til forskjeftet (14, 6). Munningen er (24, 4). Ermet er ca. 3 kildepiksler tykt, med farge per figur: Leila `#8b3c08` med lysere stripe `#95511e` øverst, Fredrik `#ecece6` med skyggestripe `#bec0c6` nederst. Fredrik: akse (16, 19), skuldre (11, 17) og (21, 17). Rekkefølge (valgt 29.12.): kropp, høyre erme (til forskjeftet), våpen, venstre erme (til avtrekkeren, foran kolben), og til slutt avtrekkerhånda øverst så ermet ikke dekker den. Alt tegnes alltid foran kroppen. Speiles med figuren. Trenger per figur: akse og to skuldre; per tohånds-arm: pivot, munning og to holdepunkter. Enhåndsvåpen (pistolen) virker som før.
- [x] **Hurt-ansikt for spilleren (29.12.).** *(Ferdig: `PLAYER_HURT_FACE_MS` 150 i `constants.py`, `PlayerArt.hurt_face`, `overlay` i `Sprite.draw`. Figurer som låner Fredriks tegninger, får også ansiktet hans. Skader som skjoldet tar, gir bare blinking.)* Når spilleren tar skade på helsen, tegnes et ansikts-overlegg (`player/<figur>/hurt/<retning>.png`, 32×32 med bare ansiktspikslene) oppå kroppsframen i ca. 150 ms, så tar blinkingen over. Kroppen, armen og våpenet tegnes som vanlig. Usårbarheten etterpå gir naturlig cooldown. Fredriks idle-animasjon flytter hodet (opptil 2 px i frame 2–7), så mens overlegget vises må idle stå på frame 0. Gange er trygt (ansiktet står likt). Mangler en retning, brukes `side`.
- [x] **Cooldown på hurt-framen (29.12.).** *(Ferdig: `ENEMY_HURT_FRAME_MS` 150 og `ENEMY_HURT_FRAME_COOLDOWN_MS` 400 i `constants.py`.)* Før ble `hurt_until` på nytt ved hvert treff (`Enemy.on_hit`), så en fiende som skytes kontinuerlig (maskingevær) står fast i hurt-framen. Hurt-framen skal vises i en kort periode (ca. 150 ms, eller `flinch_ms`) og så ikke kunne vises igjen før en cooldown har gått (ca. 400 ms fra den startet). Et nytt treff mens den vises skal ikke forlenge den. Det hvite blinket og tinten har egen logikk og kan fortsatt vises på hvert treff (blinket har allerede `ENEMY_HIT_FLASH_COOLDOWN_MS`). Konstanter i `constants.py`, test i `tests/entities/`.
- [x] **Animerte kuler.** *(Ferdig: `bullet_sprite` kan peke på en mappe, og `bullet_frame_ms` (80) styrer farten. `EnemyCast` bruker `bullet/caster`, tegnet i 24 px så kjernen er like stor som treffboksen.)* Før tok `bullet_sprite` bare én PNG (`bullet/<navn>.png`). Støtt en mappe med frames (`bullet/<navn>/0.png …`) som spilles i loop mens kula flyr. Først ute: casterens kule i `assets/sprites/bullet/caster/0–2.png` (16×16), som `EnemyCast` bør bruke. Fargene på kula kommer senere.
- [x] **Kameraet følger pekeren litt (#44).** *(Ferdig: `CAMERA_LOOK_FRACTION` 0.2, `CAMERA_LOOK_MAX` 160 px, `CAMERA_LOOK_SMOOTH_MS` 120 i `constants.py`. `screen_to_world` tar nå også med kamerarist.)* Flytt kameramålet 15–25 % mot pekeren, med øvre grense og glatting (lerp med `dt`); konstanter i `constants.py`. Regn fra pekerens skjermposisjon (ellers mater kameraet seg selv). `screen_to_world` må fortsatt treffe, kamerarist skal virke oppå, og kameraet skal ikke drive i pause/belønning/etasjebytte. Test i `tests/core/`.
- [x] **Konspirasjonsteoretikeren (erstatter Dugnadsgeneralen).** *(Koden er ferdig: `CasterEnemy` i `elite_enemies.py`, våpenet er `EnemyCast` i `gun.py`. `BruteEnemy` er borte, også fra fiendepoolene og kartbokstaven `R`.)* 700 ms varsel med hendene i været, så fem gnister jevnt fordelt i en 40° vifte (10° mellom hver), 300 px/s, 450 px rekkevidde, 2,2 s mellom kastene. Bare den første gnisten som treffer, gjør skade (usårbarheten etterpå).
  - [x] Sprites ligger i `assets/sprites/enemy/caster/` (29.12.): `idle.png`, `walk/0–1`, `windup/0–2` (hendene opp med lyn), `strike.png` (kastet) og duen i `due/` (`sitt/0–1`, `fly/0–3`, `skremt.png`).
  - [x] `windup/0–2` spilles én gang over varselet (`cast_windup_ms` delt på antall frames). Reserven i koden er fjernet.
  - [ ] Slett `assets/sprites/enemy/brute/`. Ingenting i koden bruker den lenger.
  - Lyden til kastet mangler, se «Lyd – middels» i seksjon 1.
  - [x] **Duen som følgesvenn (bare pynt, ingen hitboks).** *(Koden er ferdig: `src/entities/companion.py`. `CasterEnemy` hekter den på når `enemy/caster/due/` finnes. Den letter når `_sprite_frame()` gir `windup` eller `strike`.)* Egne sprites i `enemy/<navn>/due/` (`sitt`, `fly/0…n`, ev. `skremt`). Sitter på et festepunkt på eieren når han står/går (punktet speiles med `flip_x`), letter og sirkler over ham under `windup`/kast, og lander igjen etterpå. Når eieren dør, flyr den bort ut av skjermen. Tegnes etter eieren, så den ligger over ham. Ikke truffet av kuler. Utkast: duen står med føttene i (9, 15) på sitt 16×16-lerret og festes på toppen av hånda hans, (25, 19) i figurens 32×32-lerret (begge i kildepiksler, 3×). Duen vender mot høyre og speiles når den flyr mot venstre.
- [x] **Arm per figur og våpen (designvalg B, 26.12.).** *(Koden er ferdig: `src/view/player_art.py`. Tegningene som mangler, står under 1.)*
  - **Slik legger du inn en ny arm:** lagre `arm/<våpen>.png`, og legg til en linje under figurens `arms` i `character_data.py` med pivot og munning. Til da brukes pistol-armen. En figur uten `arms` låner alt fra Fredrik.
  - **Hvileanimasjonen** har 100 ms per frame og spilles én gang per stopp, etter tre sekunder i ro. Beveger spilleren musa, avbrytes den til neste stopp.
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
  - Designidé (Fredrik, 26.12.): en kvinnelig treningsinfluenser, så ikke alle fiendene er menn. Hopp-pause-hopp passer til intervalltrening.
- [x] **Maskinpistol til Johanne** (uzi-aktig). *(Ferdig: `MachinePistol` er et nytt, femte våpen ved siden av maskingeværet. Startvåpenet til Johanne, og kan dukke opp som belønning.)* 6 i skade, 65 ms mellom skuddene, 18° spredning, 500 px rekkevidde, 24 skudd.
  - [ ] Arm (`arm/machine_pistol.png`) og lyder (`weapons/machine_pistol/`: `shoot`, `reload_out`, `reload_in`) mangler. Til da er den stum og bruker pistol-armen.
  - **Åpent (når tegningen kommer):** én eller to hender? Den er satt til én. Med to: sett `two_handed = True` og tegn `tohand/`-kropp.
- [ ] **Våpenbalanse.** Sammenlign DPS og juster. I dag, i magasinet / med omlading: pistol 57/46, hagle 80/63 (alle hagl treffer), maskingevær 100/56, maskinpistol 90/51 (færre treff på avstand), snikskytter 25/20 når den treffer én gang per fiende. Snikskytteren trenger mer skade når feilen over er rettet.
  - [x] Nivåbonusen favoriserte raske våpen (+4 skade per kule). *(Ferdig: +20 % per nivå for alle våpen, `XP_DAMAGE_BONUS_PER_LEVEL`. Pistolen er som før; på nivå 6 har alle våpen 2× skade. Bonusen ligger på spilleren.)*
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

**Foreslått rekkefølge:** (1) klokka i pause, så de andre små feilene, (2) hitbokser, snikskytterfeilen, slag-range og våpenbalanse, (3) munningsflamme og fart i tomme rom, (4) nøkkel til bossen, powerups og vanskelighet for etasje 1, (5) kart og startrom.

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
