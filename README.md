# QGIS 3 → 4 betűjavítás (qgis4-font-autofix)

QGIS 4 plugin, amely a QGIS 3-ban készült projektek betöltésekor **automatikusan kijavítja az elromlott betűvastagságokat** (eltűnt félkövér, rossz vastagságú feliratok), és üzenetsávban jelzi, mit javított.

*English summary below.*

## A probléma

A QGIS 4 Qt6-ra váltott, és a Qt6 más skálán tárolja a betűvastagságot:

| | Qt5 (QGIS 3) | Qt6 (QGIS 4) |
|---|---|---|
| Normál | 50 | 400 |
| Félkövér | 75 | 700 |

A QGIS 3-as projektekben a `<text-style fontWeight="75">` értékeket a QGIS 4 nem számolja át, ezért a félkövér feliratok vékonyak lesznek, a normálok pedig elcsúsznak. A lokalizált stílusnevek (pl. `namedStyle="Félkövér"`) ékezetei is elveszhetnek (`"F?lk?v?r"`), és a betűtípus emiatt sem a jó változattal jelenik meg.

Ez minden szövegformátumot érint: réteg feliratait, nyomtatási elrendezések címkéit, jelmagyarázatát, méretarányát, a térképkeret-rácsot és a megjegyzéseket.

## Mit csinál a plugin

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

## Telepítés

1. Töltsd le a legfrissebb `qgis4_font_autofix-x.y.z.zip` fájlt a [Releases](https://github.com/danzig666/qgis4-font-autofix/releases) oldalról.
2. QGIS 4-ben: **Bővítmények > Bővítmények kezelése és telepítése > Telepítés ZIP-ből**, és válaszd ki a zip-et.
3. Ellenőrizd, hogy a „QGIS 3 → 4 betűjavítás” be van-e pipálva.

Kézi telepítés: a `qgis4_font_autofix` mappát másold ide:
`%APPDATA%\QGIS\QGIS4\profiles\default\python\plugins\`

Követelmény: QGIS 4.0 vagy újabb, 4.4-gyel tesztelve.

## Korlátok

- Ha a projekt mappája nem írható, az automatikus javítás kimarad, és erről figyelmeztetést kapsz.
- A plugin csak a `<text-style>` elemekben tárolt szövegformátumokat javítja. A régi, egyszerű `QFont` beállításokhoz (pl. a „Betű jelölő” szimbólumokhoz) nem nyúl.

---

## English summary

QGIS 4 moved to Qt6, which stores font weights on a 100–900 scale instead of Qt5's 0–99. QGIS 3 projects opened in QGIS 4 therefore lose bold labels, and localized style names can get corrupted (e.g. `"F?lk?v?r"`). The fonts of labels, layout items, legends, scale bars, grids and annotations are all affected.

This plugin hooks into project opening, converts Qt5 `fontWeight` values to the Qt6 scale, repairs corrupted `namedStyle` values, loads the fixed project and shows what it changed in the message bar. The file on disk is left untouched until you save the project.

Install it from the release zip via *Plugins > Manage and Install Plugins > Install from ZIP*. The UI is in Hungarian.

## Licenc

GPL-2.0-or-later, lásd: [LICENSE](LICENSE).
