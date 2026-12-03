# QGIS 3 → 4 Font Fix (qgis4-font-autofix)

**[English](#english) | [Magyar](#magyar)**

---

<a id="english"></a>

## English

A QGIS 4 plugin that **automatically fixes broken font weights** (lost bold, wrong-weight labels) when you open a project made in QGIS 3, and tells you in the message bar what it fixed.

The user interface follows the QGIS language: Hungarian on a Hungarian QGIS, English on every other language.

### The problem

QGIS 4 moved to Qt6, which stores font weights on a different scale:

| | Qt5 (QGIS 3) | Qt6 (QGIS 4) |
|---|---|---|
| Normal | 50 | 400 |
| Bold | 75 | 700 |

QGIS 4 doesn't convert `<text-style fontWeight="75">` values in QGIS 3 projects, so bold labels turn thin and normal ones shift. Localized style names (e.g. `namedStyle="Félkövér"`) can also lose their accented characters (`"F?lk?v?r"`), so the font is not shown in the right style either.

This affects every text format: layer labels, layout labels, legends, scale bars, map grids and annotations.

### What the plugin does

When a project is opened (Project > Open, recent projects, drag & drop, command line), **before it is loaded**, the plugin:

1. Scans the project file (`.qgs` / `.qgz`).
2. Converts Qt5 `fontWeight` values (0–99) to the Qt6 100–900 scale.
3. Repairs corrupted style names based on weight and italic (`Regular`, `Bold`, `Italic`, `Bold Italic`).
4. Loads the fixed project and lists the fixes in a green message bar. The **Details** button shows the full list.

```
Fixed: 240 font weight(s) (Qt5 → Qt6 scale), 8 corrupted font style name(s).
Save the project to write the fix to the file.   [Details]
```

**The original file on disk is not changed.** The project opens as modified (unsaved), and the fix is only written to the file when you save. Until you save it in QGIS 4, the file still works in QGIS 3.

Good to know:

- Relative layer paths and auxiliary storage (`.qgd`) are preserved. The plugin writes the fixed temporary copy into the project's folder, deletes it after loading, and restores the project's file name to the original.
- If there's nothing to fix, it does nothing, so opening the same file repeatedly is safe.
- It also fixes projects already saved in QGIS 4 that still carry the broken values, because a weight below 100 is always wrong in QGIS 4.
- If a project is loaded some other way (e.g. another plugin calls `QgsProject.read()`), the plugin reloads it fixed afterwards.

### Menu

**Plugins > QGIS 3 → 4 Font Fix**

- *Fix fonts automatically when a project is opened*: on/off (on by default).
- *Check / fix current project now*: manual check and fix.

Fixes are also written to the **QGIS log**, on the "QGIS 3→4 font fix" tab.

### Installation

1. Download the latest `qgis4_font_autofix-x.y.z.zip` from [Releases](https://github.com/danzig666/qgis4-font-autofix/releases).
2. In QGIS 4: **Plugins > Manage and Install Plugins > Install from ZIP**, and pick the zip.
3. Make sure "QGIS 3 → 4 Font Fix" is ticked.

Manual install: copy the `qgis4_font_autofix` folder to
`%APPDATA%\QGIS\QGIS4\profiles\default\python\plugins\`

Requirement: QGIS 4.0 or later (tested with 4.4).

### Limitations

- If the project folder is not writable, the automatic fix is skipped and you get a warning.
- Only text formats stored in `<text-style>` elements are fixed. Plain legacy `QFont` settings (e.g. font marker symbols) are left alone.

---

<a id="magyar"></a>

## Magyar

QGIS 4 plugin, amely a QGIS 3-ban készült projektek betöltésekor **automatikusan kijavítja az elromlott betűvastagságokat** (eltűnt félkövér, rossz vastagságú feliratok), és üzenetsávban jelzi, mit javított.

A felület a QGIS nyelvét követi: magyar QGIS-en magyar, minden más nyelven angol.

### A probléma

A QGIS 4 Qt6-ra váltott, és a Qt6 más skálán tárolja a betűvastagságot:

| | Qt5 (QGIS 3) | Qt6 (QGIS 4) |
|---|---|---|
| Normál | 50 | 400 |
| Félkövér | 75 | 700 |

A QGIS 3-as projektekben a `<text-style fontWeight="75">` értékeket a QGIS 4 nem számolja át, ezért a félkövér feliratok vékonyak lesznek, a normálok pedig elcsúsznak. A lokalizált stílusnevek (pl. `namedStyle="Félkövér"`) ékezetei is elveszhetnek (`"F?lk?v?r"`), és a betűtípus emiatt sem a jó változattal jelenik meg.

Ez minden szövegformátumot érint: réteg feliratait, nyomtatási elrendezések címkéit, jelmagyarázatát, méretarányát, a térképkeret-rácsot és a megjegyzéseket.

### Mit csinál a plugin

Projekt megnyitásakor (Projekt > Megnyitás, legutóbbi projektek, behúzás, parancssor), **még a betöltés előtt**:

1. Átnézi a projektfájlt (`.qgs` / `.qgz`).
2. A Qt5-ös `fontWeight` értékeket (0–99) átszámolja a Qt6-os 100–900-as skálára.
3. A sérült stílusneveket a vastagság és a dőltség alapján kijavítja (`Regular`, `Bold`, `Italic`, `Bold Italic`).
4. A javított projektet tölti be, és a zöld üzenetsávban kiírja, mit javított. A **Részletek** gomb a teljes listát mutatja.

```
Javítva: 240 betűvastagság (Qt5 → Qt6 skála), 8 sérült betűstílus-név.
Mentsd a projektet, hogy a javítás a fájlba kerüljön.   [Részletek]
```

**Az eredeti fájl a lemezen nem változik.** A projekt mentetlen (módosított) állapotban nyílik meg, és a javítás csak mentéskor kerül a fájlba. Így a fájl QGIS 3-ban továbbra is használható, amíg nem mented QGIS 4-ben.

További tudnivalók:

- A relatív rétegútvonalak és a kiegészítő adatok (`.qgd`) megmaradnak. A plugin a javított ideiglenes másolatot a projekt mappájába írja, betöltés után törli, a projekt fájlneve pedig az eredeti lesz.
- Ha nincs mit javítani, nem csinál semmit, így ugyanazt a fájlt többször is nyugodtan megnyithatod.
- A már QGIS 4-ben elmentett, de még hibás projekteket is javítja, mert QGIS 4-ben a 100 alatti vastagság mindig hibás.
- Ha egy projekt más úton töltődik be (pl. egy másik plugin `QgsProject.read()`-del olvassa be), a plugin utólag javítva újratölti.

### Menü

**Bővítmények > QGIS 3 → 4 betűjavítás**

- *Automatikus javítás projekt betöltésekor*: be/ki kapcsolás (alapból be).
- *Aktuális projekt ellenőrzése / javítása most*: kézi ellenőrzés és javítás.

A javítások a **QGIS naplójába** is bekerülnek, a „QGIS4 betűjavítás” fülre.

### Telepítés

1. Töltsd le a legfrissebb `qgis4_font_autofix-x.y.z.zip` fájlt a [Releases](https://github.com/danzig666/qgis4-font-autofix/releases) oldalról.
2. QGIS 4-ben: **Bővítmények > Bővítmények kezelése és telepítése > Telepítés ZIP-ből**, és válaszd ki a zip-et.
3. Ellenőrizd, hogy a „QGIS 3 → 4 betűjavítás” be van-e pipálva.

Kézi telepítés: a `qgis4_font_autofix` mappát másold ide:
`%APPDATA%\QGIS\QGIS4\profiles\default\python\plugins\`

Követelmény: QGIS 4.0 vagy újabb, 4.4-gyel tesztelve.

### Korlátok

- Ha a projekt mappája nem írható, az automatikus javítás kimarad, és erről figyelmeztetést kapsz.
- A plugin csak a `<text-style>` elemekben tárolt szövegformátumokat javítja. A régi, egyszerű `QFont` beállításokhoz (pl. a „Betű jelölő” szimbólumokhoz) nem nyúl.

---

## License / Licenc

GPL-2.0-or-later, see / lásd: [LICENSE](LICENSE).
