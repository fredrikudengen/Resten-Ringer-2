# Resten Ringer 2: oversikt

Et kart over koden: hvor ting ligger, hvordan en frame flyter gjennom spillet, og hvor du går for å endre noe. Detaljer står i kildekoden. Her står bare det du trenger for å finne frem.

## Spillet i korte trekk

Du er kidnappet av en mystisk organisasjon og prøver å rømme bygningen, én etasje om gangen. Rekkefølgen er kjeller, NAV-kontor, OpenAI-datasenter og Det ovale kontor. Hver etasje er et prosedyregenerert nett av rom med kamp-, elite-, belønnings- og bossrom. Tonen er satirisk og nær hverdagen, og humoren ligger foreløpig mest i det visuelle.

```bash
pip install -r requirements.txt
python src/app/main.py       # start spillet
python -m pytest tests/      # kjør alle testene
```

## Mappekart

```
src/
  app/main.py            pygame-løkka: events → update(dt) → draw → flip
  character_data.py      spillbare figurer (Fredrik, Johanne, Jonathan, Leila)
  gamestates/            skjermene i spillet (meny, spill, pause, belønning …)
  controller/            tastatur/mus → spillerbevegelse og kollisjon
  core/                  motoren: World, kamera, HUD, konstanter, lagring, debug
  entities/              spilleren og alle fiendene
    enemies/             fiendeklasser + felles bevegelse/stifinning
  components/            ting entitetene bruker: kuler, våpen, powerups, relikvier, dører, kister
  rooms/                 etasjegenerering, romkart, progresjon, minimap
    maps/<type>/*.txt    romlayoutene som tekstfiler
  view/                  tegning og lyd: sprites, fonter, armer, etterbilder, tiles, lyd
assets/
  sprites/               PNG-er, organisert som sprites/<gruppe>/<navn>/…
  tiles/                 gulv, vegger og dører
  sfx/, music/           lydeffekter (.ogg) og musikk (.wav)
tests/                   pytest, med samme inndeling som src/
tools/make_tiles.py      tegner tilene i assets/tiles/ (palett og detaljnivå står øverst)
docs/                    denne fila
resten-ringer.spec       PyInstaller-oppsett for release-bygg
notes.md                 løse notater og ideer
```

Merk at `src/core/__init__.py` er tom med vilje. Importer derfor fra undermodulene, for eksempel `from src.core.world import World`. Ellers oppstår en sirkulær import mellom `core` og `entities`.

## Hva skjer i én frame

```
src/app/main.py
  └─ StateMachine.update(dt)                 (gamestates/state_machine.py)
       └─ aktiv state, f.eks. PlayingState   (gamestates/playing.py)
            ├─ player_input()                bevegelse og kollisjon (controller/gamecontroller.py)
            ├─ camera.update()
            ├─ world.update()                (core/world.py)
            │    ├─ hver fiende: move() → coast() → separasjon
            │    │    └─ henter pending_bullets / pending_spawns fra fienden
            │    ├─ kuler: flytt, treff fiender/spiller
            │    ├─ powerups: plukk opp
            │    └─ partikler
            ├─ room_manager.update()         rom ryddet? dører, kiste, neste rom (rooms/room_manager.py)
            ├─ skyting og reload for spilleren
            └─ bytter state hvis bossbelønning, rombelønning eller død
```

Fiendene legger aldri kuler eller minions rett inn i verden. De legger dem i `pending_bullets` eller `pending_spawns`, og `World` henter dem derfra.

`StateMachine` eier alt som varer gjennom et løp: `world`, `player`, `room_manager`, `hud` og `camera`. Disse er `None` frem til `start_game()` kjøres fra figurvalget.

## Skjermene (gamestates)

```
MAIN_MENU ⇄ SETTINGS ⇄ PAUSED
MAIN_MENU → CHARACTER_SELECT → PLAYING ⇄ PAUSED
                                  │
                                  ├─ kiste i belønningsrom → ROOM_REWARD → PLAYING
                                  ├─ boss beseiret → BOSS_REWARD → FLOOR_TRANSITION → PLAYING (ny etasje)
                                  └─ død → GAME_OVER
```

| Fil | Innhold |
|---|---|
| `basestate.py` | `State`-enumen og `BaseState` (handle_event/update/draw) |
| `state_machine.py` | Eier løpet og bytter mellom states |
| `playing.py` | Hovedløkka under spill (se over) |
| `reward_base.py` | `RewardState`: kortvalg, felles for begge belønningsskjermene, og `STAT_UPGRADES` |
| `room_reward.py` / `boss_reward.py` | Tynne subklasser: ett tilbud og mulig å hoppe over, eller tre tilbud og videre til ny etasje |
| `settings.py` | Volum for musikk og lydeffekter. Lagres og lastes av `core/settings.py` |
| `ui_helpers.py` | `TextMenu`/`TextButton` (tekstmeny med markør, W/S + Enter + mus), `Button`, `draw_overlay`, `draw_panel` |

## Fiendene

Alle fiendene arver fra `Enemy` (`entities/enemies/enemy.py`). Den får bevegelse fra `MovementMixin` (`movement.py`) og siktlinje og A*/BFS fra `PathfindingMixin` (`pathfinding.py`).

**`Enemy.move()` er en mal.** Den kjører alltid samme rekkefølge:

```
død? → _react_to_hit → _sense → knockback → _update_state → _update_facing
```

`idle`, `chase` og `search` ligger i `Enemy`. En fiendetype overstyrer bare de hookene den trenger. Den skriver aldri sin egen `move()`.

| Hook | Brukes til |
|---|---|
| `_react_to_hit` | Hva et treff gjør med tilstanden |
| `_sense` | Om fienden ser spilleren (avstand og siktlinje) |
| `_start_chase` | Hva som nullstilles når jakten starter |
| `_chase` | Hva fienden gjør hver frame i `chase` |
| `_update_special_state` | Egne tilstander: `attack`, `lunge_windup`, `lunge`, `shoot`, `reload`, `dazed` |
| `_sprite_frame` | Hvilken sprite-frame som vises |

To mixins gjenbrukes av flere fiender:

- **`WindupMeleeMixin`** lader opp et slag (`attack`) og slår etter `attack_windup_ms`. Den gir frames `windup` og `strike`.
- **`LungeMixin`** lader opp (`lunge_windup`) og kaster seg mot spilleren (`lunge`), med etterbilder.

| Klasse | Kjeller-figur | Fil | Spesielt |
|---|---|---|---|
| `SwarmEnemy` | Rotta | `enemy_types.py` | Svak, kommer i flokk |
| `FastEnemy` | Edderkoppen | `enemy_types.py` | Rask, kontaktskade |
| `ScoutEnemy` | — | `elite_enemies.py` | Vet alltid hvor du er og jager uten å se deg |
| `ShooterEnemy` | Dressmannen | `enemy_types.py` | `RangedEnemy`: sikter med arm, skyter, strafer, lader om. Samme figur på alle etasjer |
| `MarksmanEnemy` | Dressmannens kollega | `enemy_types.py` | `RangedEnemy` med rifle: treffer bedre, beveger seg mindre |
| `AssassinEnemy` | Bodtyven | `elite_enemies.py` | `LungeMixin` |
| `SlowEnemy` | Muggsoppen | `elite_enemies.py` | `WindupMeleeMixin` |
| `CasterEnemy` | Konspirasjonsteoretikeren | `elite_enemies.py` | `RangedEnemy`: varsler med hendene i været, og kaster så en vifte med trege gnister på kort hold. Due på hånda som pynt (`entities/companion.py`) |
| `TankEnemy` | Oljefyren | `elite_enemies.py` | `WindupMeleeMixin`, mye liv |
| `WardenBoss` | Grunnmuren | `boss_enemies.py` | `LungeMixin`: utfall med smell i gulvet eller veggtreff, svimmel (`dazed`) etterpå. Skader ved berøring, kaller på hjelpere. Usårbar overgang (`transition`) til fase 2 ved 50 % liv. Treffboksen er mindre enn spriten (`_sprite_rect`) |

**Bokser** (`entity.py`, trykk `P` for å se dem): `rect` er hele bildet (tegning, sikting, powerups), `hurt_rect` er det kuler og slag treffer (rødt), og `wall_rect` er det som stopper mot vegger og dører (blått).

Skytterne (`ranged_enemies.py`) bruker `AimArm` (`view/aim_arm.py`). Den roterer arm-spriten rundt skulderen, og kulene går ut fra munningen.

## Rom og etasjer

1. **`floor_generator.py`** lager etasjen. Den bygger en hovedsti fra start til boss, lar sidegrener vokse ut og gir hvert rom en type. Størrelse og form styres av konstantene øverst i fila.
2. **`floor_map.py`** inneholder resultatet: et rutenett av `RoomNode`-er.
3. **`room_registry.py`** leser romlayoutene fra `rooms/maps/<type>/*.txt` (via `room_data.py`) og velger en layout som passer dørene rommet trenger.
4. **`grid_room.py`** gjør layouten om til tiles og spawnpunkter.
5. **`room_manager.py`** laster rommet inn i `World`. Den plasserer vegger, fiender, powerups, dører og kiste, åpner dørene når rommet er ryddet og flytter deg til neste rom.
6. **`progression.py`** øker vanskelighetsgraden for hvert andre ryddede rom. Det bestemmer hvilke fiender `E` kan bli (`ENEMY_POOL`) og hvor mye sterkere de blir (`scale_enemy`).

### Tegnene i romkartene

Tegnforklaringen er definert i `CHAR_TO_TILE` og `CHAR_TO_SPAWN` i `core/constants.py`.

| Tegn | Betyr |
|---|---|
| `#` | Vegg |
| `.` | Gulv |
| `,` | Utenfor rommet (tegnes ikke) |
| `D` | Mulig dør (må stå på kanten) |
| `E` | Tilfeldig fiende, valgt etter progresjonsnivå |
| `P` | Tilfeldig powerup |
| `W` `F` `K` `G` `M` | Swarm, Fast, Scout, Shooter, Marksman |
| `L` `T` `A` `R` | Slow, Tank, Assassin, Caster |
| `B` | Bossen |
| `S` `C` `H` | Speed-, attack- og shield-powerup (brukes til testing; vanlige rom bruker `P`) |


## Spilleren, våpen og buffs

- **`entities/player.py`** inneholder stats, dash, skyting, XP og level, relikvier og buffs. Figurdataene kommer fra `character_data.py`.
- **`components/gun.py`** inneholder `Gun` og subklassene. Spillerens våpen er `Pistol`, `Shotgun`, `MachineGun`, `MachinePistol` og `SniperRifle`. Fiendenes våpen er `EnemyPistol`, `EnemyRifle` og `EnemyCast`. Hver klasse har sin egen fire rate, ammo og reload.
- **`components/power_up.py`** har powerups som virker en tid (`Speed`, `Attack`, `Shield`). De lagres i `player.buff_timers`. Plukker du opp en som allerede er aktiv, fornyes timeren. Bonusen stables ikke. `Health` virker med en gang.
- **Skjold er sin egen pool.** `player.shield` tar skade før `player.health`. Hold dem adskilt, siden flere ting klipper `health` til `max_health`.
- **`components/relics.py`** har passive effekter med hooks: `on_equip`, `on_kill`, `on_hit` og `on_dash`.

## Grafikk og lyd

- **Sprites.** Fiendene laster hele mappen sin med `self._load_sprite("enemy/<navn>")` (`Enemy._load_sprite` → `AssetManager.animations`). Navnet på filen eller undermappen er navnet på animasjonen:
  - `idle.png` er en stillestående animasjon med én frame.
  - `walk/0.png`, `walk/1.png` … er en animert. Framene sorteres etter tallet, og finnes både `idle.png` og `idle/`, brukes mappen.
  - Navnene koden ber om er `idle`, `walk`, `hurt`, `windup`, `strike` og `lunge`. Uten `hurt.png` brukes første `idle`-frame.

  Du kan altså gjøre en stillestående figur animert bare ved å bytte `idle.png` med en `idle/`-mappe, uten å endre koden. Bildene skaleres til `base_size`. Mangler en fiende framen den ber om, faller den tilbake til `idle` (`_visual_frame()`). Spilleren lister fortsatt framene sine selv i `Player.__init__`, fordi den har en undermappe per retning.
- **Tiles.** Tilene er 32×32 og tegnes 3× forstørret, så `TILE_SIZE` er 96. Det er samme pikselstørrelse som figurene. `GridRoom._build_tile_art` velger tile for hver rute:
  - **Gulv** får en tilfeldig, men stabil variant.
  - **Vegger fyller alltid hele tilen**, akkurat som kollisjonen. En vegg med gulv rett sør for seg viser fronten, med murblokker og rør. Alle andre vegger viser veggtoppen.
  - **Kantlag.** Veggtoppen får en lys kant mot hver side som grenser mot gulv. Kantene er egne lag, og et tile-navn med `+`, som `wall_solid_1+wall_edge_e`, settes sammen av `TileSet`.
  - **Dører.** Døra i toppveggen sitter i fronten. Døra i side- og bunnvegger ligger i veggtoppen.
  - **Gulv rett under en vegg** får en skygge (`floor_shadow`).

  Navnene og vektene står i `TILE_ART_*` og `DOOR_ART` i `core/constants.py`. Kjelleren bruker palett A2 «Betong» med detaljnivå A «Roligere».

  Tilene lages av `python tools/make_tiles.py`. Vil du justere farger eller detaljer, endrer du skriptet og kjører det på nytt i stedet for å tegne PNG-ene for hånd.
- **Fonter.** Bruk `font(størrelse, bold)` fra `view/fonts.py`. Den cacher fontene. Ikke kall `pygame.font.SysFont` direkte, for det er tregt. Fonten byttes for hele spillet via `DEFAULT_FONT`.
- **Etterbilder.** Lunge og dash bruker `AfterimageTrail` (`view/afterimage.py`).
- **Lyd.** `sound.play("enemy/hit")` spiller `assets/sfx/enemy/hit.ogg` (`view/sound_manager.py`). Finnes ikke den filen, velges en tilfeldig av variantene `hit_0.ogg`, `hit_1.ogg` …, aldri den samme to ganger på rad. Våpenlyder ligger i `assets/sfx/weapons/<våpen>/` (`shoot`, `reload_out`, `reload_in`). Fiendens stemme ved treff velges av `voice` på klassen (`light`, `medium`, `heavy`), og varselet før et slag startes av `Enemy._telegraph`, så smellet i lyden kommer når slaget utløses. Råopptakene og skriptene som lager lydene ligger i `assets/sfx/lydopptak/`, som holdes utenfor release-builden. Hver powerup har sin egen lyd i `sound_name`. Lyder som ikke skal gjentas for tett, får egen pause i `SoundManager.THROTTLE_MS` (f.eks. `enemy/alert`, så et helt rom bare gir ett varsel), og lyder som bare skal høres av og til, får en sjanse i `SoundManager.CHANCE`. Musikk per etasje settes i `StateMachine.play_music_for_floor`, og menysangen (`MENU_MUSIC`) starter i `MainMenuState.on_enter`.

## Slik gjør du vanlige endringer

**Justere balansen.** Verdiene ligger nær der de brukes:

| Hva | Hvor |
|---|---|
| Fiendestats | Klasseattributtene øverst i hver fiendeklasse |
| Etasjestørrelse og form | Toppen av `floor_generator.py` |
| Vanskelighetskurve og fiendepooler | `progression.py` |
| Spiller, UI og buff-varighet | `core/constants.py` |
| Spillbare figurer | `character_data.py` |

**Legge til en ny fiende:**
1. Lag klassen i `enemy_types.py` eller `elite_enemies.py`. Arv fra `Enemy` og en eventuell mixin, og overstyr hooks i stedet for `move()`.
2. Eksporter den i `entities/enemies/__init__.py` og `entities/__init__.py`.
3. Registrer den i `ENEMY_TYPES` (`entities/__init__.py`) og `TAG_TO_ENEMY` (`room_manager.py`). Vil du ha et eget tegn i romkartene, legger du det til i `CHAR_TO_SPAWN`.
4. Legg den i `ENEMY_POOL` i `progression.py` på de nivåene den skal kunne dukke opp.
5. Legg spritene i `assets/sprites/enemy/<navn>/` (minst `idle.png`), og kall `self._load_sprite("enemy/<navn>")` i `__init__`.
6. Utvid `tests/entities/test_enemy_state_machine.py` hvis fienden har nye tilstander.

**Legge til et rom:** lag en ny `.txt` i `rooms/maps/<type>/`. Den plukkes opp automatisk.

**Legge til en ny asset-mappe** utenfor `assets/` eller `src/rooms/maps`: legg den til under `datas` i `resten-ringer.spec`. Ellers mangler den i release-bygget.

**Lagre data mellom løp:** bruk alltid `core/save_data.py`. Den skriver til brukerens datamappe og aldri ved siden av programfila.

## Tester

- **Inndeling.** `tests/` er delt som `src/`. Testene importerer uten `src.`-prefiks, for eksempel `from entities.player import Player`.
- **Felles hjelpere** ligger i `tests/fakes.py`:
  - `set_ticks(monkeypatch, ms)` fryser klokka.
  - `OpenRoom` er et rom uten vegger.
  - `FakePlayer` er en enkel spiller å teste fiender mot.
- **Fiendenes oppførsel.** `tests/entities/test_enemy_state_machine.py` låser hvordan alle fiendetypene bytter tilstand. Kjør den etter endringer i fiendene.
- **Doble moduler.** Testene og spillet importerer på ulike måter, så noen moduler lastes to ganger. `State` fra `gamestates.basestate` og fra `src.gamestates.basestate` er for eksempel to ulike enumer. Sammenlign `.name` når en test krysser den grensen.
- **CI.** Den kjører `python -m pytest tests/` ved hver push.
