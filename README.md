# Resten Ringer 2

Du er kidnappet av en mystisk organisasjon og må rømme fra bygningen, én etasje om gangen.
Resten Ringer 2 er et top-down roguelike med skyting, prosedyregenererte etasjer og en satirisk tone.
Det er oppfølgeren til kultklassikeren Resten Ringer.

Hver etasje er et nett av rom med vanlige kamprom, elitefiender, belønningsrom og en boss.
Du rydder rommene, plukker opp powerups, velger oppgraderinger og prøver å komme deg opp til neste etasje.
Dør du, begynner du på nytt.

---

## Last ned og spill

Ferdige versjoner for Windows, Mac og Linux ligger under
**[Releases](https://github.com/fredrikudengen/Resten-Ringer-2/releases)**.
Last ned fila for ditt system og start den. Du trenger ikke installere noe.

| System  | Fil                             | Første gang                                                                |
|---------|---------------------------------|----------------------------------------------------------------------------|
| Windows | `resten-ringer-windows.exe`     | Kommer en blå SmartScreen-advarsel: trykk **Mer info** → **Kjør likevel**. |
| Mac     | `resten-ringer-mac`             | Høyreklikk fila → **Åpne**, og bekreft. Gatekeeper stopper den ellers.     |
| Linux   | `resten-ringer-linux`           | Gjør fila kjørbar: `chmod +x resten-ringer-linux`, og kjør `./resten-ringer-linux`. |

Advarslene kommer fordi spillet ikke er signert. Det er normalt for små hobbyprosjekter.

---

## Kontroller

| Tast / knapp     | Handling                         |
|------------------|----------------------------------|
| **WASD**         | Gå                               |
| **Mus**          | Sikt                             |
| **Venstreklikk** | Skyt (hold inne for å fortsette) |
| **Mellomrom**    | Dash                             |
| **R**            | Lad om                           |
| **ESC**          | Pause / hopp over belønning      |

---

## Figurene

| Figur    | Våpen             | Kjennetegn                      |
|----------|-------------------|---------------------------------|
| Fredrik  | Pistol            | Allrounder                      |
| Johanne  | Maskingevær       | Rask dash, lite liv             |
| Jonathan | Hagle             | Mye liv, treg                   |
| Leila    | Snikskytterrifle  | Liten og vanskelig å treffe, lite liv |

---

## Kjente begrensninger

- Bare kjelleren har fått sitt eget utseende og sin egen musikk. Etasjene over bruker foreløpig det samme.
- Bare én boss, Vaktmesteren.
- Noen lyder mangler fortsatt, blant annet våpenlydene til Johanne, Jonathan og Leila.
- Balansen er ikke ferdig.

---

## Tilbakemelding

Fant du en feil, eller har du ideer til fiender, oppgraderinger eller noe annet?
Åpne et **[GitHub-issue](https://github.com/fredrikudengen/Resten-Ringer-2/issues/new/choose)**.
Alle tilbakemeldinger hjelper.

---

## Kjøre fra kildekoden

Krever Python 3.11 eller 3.12 (pygame 2.5.2 har ikke ferdige pakker for nyere Python).

```bash
git clone https://github.com/fredrikudengen/Resten-Ringer-2.git
cd Resten-Ringer-2
pip install -r requirements.txt
python src/app/main.py
```

Testene kjøres med `python -m pytest tests/`.
Et kart over koden, hvor ting ligger og hvordan en frame flyter gjennom spillet, står i [docs/OVERSIKT.md](docs/OVERSIKT.md).
