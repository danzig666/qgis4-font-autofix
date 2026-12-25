# -*- coding: utf-8 -*-
"""
QGIS 3 -> QGIS 4 betűvastagság-javítás, Qt- és QGIS-független magja
(a qgis4_font_fix.py script logikája, fájl helyett bájtokon dolgozik).

  * fontWeight: Qt5-ös 0-99 skála -> Qt6-os 100-900 (50 -> 400, 75 -> 700 ...).
    A 100 feletti értékekhez nem nyúl, így többször lefuttatva sem árt.
  * namedStyle: ékezetvesztés miatt sérült név ("F?lk?v?r", "Norm?l") ->
    "Regular" / "Bold" / "Italic" / "Bold Italic".
"""

import io
import re
import time
import zipfile

# Qt5 QFont::Weight -> Qt6 QFont::Weight
QT5_TO_QT6 = {0: 100, 12: 200, 25: 300, 50: 400, 57: 500, 63: 600, 75: 700, 81: 800, 87: 900}


class Counter(dict):
    def __missing__(self, key):
        return 0


def qt5_to_qt6_weight(w):
    if w in QT5_TO_QT6:
        return QT5_TO_QT6[w]
    nearest = min(QT5_TO_QT6, key=lambda k: abs(k - w))
    return QT5_TO_QT6[nearest]


def style_name(weight, italic):
    bold = weight >= 700
    if bold and italic:
        return "Bold Italic"
    if bold:
        return "Bold"
    if italic:
        return "Italic"
    return "Regular"


def is_corrupt_style(name):
    return "?" in name or "�" in name


# <text-style ...> normál és escape-elt (&lt;text-style ... /&gt;) formában.
# Az idézőjelek között (pl. "a" > 5 feliratkifejezés) és az escape-elt címke
# végén a > jel nyersen is állhat, ezért az értékeket egyben kell átlépni.
TAG_RE = re.compile(
    r'<text-style\b[^>"]*(?:"[^"]*"[^>"]*)*>'
    r'|&lt;text-style\b(?:&quot;[^"<]*?&quot;|"[^"<]*"|(?!&gt;|&quot;)[^>"<])*(?:>|&gt;)', re.S)


def fix_tag(tag, stats):
    q = '&quot;' if '&quot;' in tag and '"' not in tag.replace('&quot;', '') else '"'

    def attr(name):
        return re.compile(r'\b' + name + '=' + re.escape(q) + r'(.*?)' + re.escape(q))

    w_re, s_re, i_re = attr('fontWeight'), attr('namedStyle'), attr('fontItalic')

    m = w_re.search(tag)
    weight = None
    if m and m.group(1).strip().lstrip('-').isdigit():
        weight = int(m.group(1))
        if weight < 100:
            new_w = qt5_to_qt6_weight(weight)
            tag = tag[:m.start(1)] + str(new_w) + tag[m.end(1):]
            stats[('weight', weight, new_w)] += 1
            weight = new_w

    m = s_re.search(tag)
    if m and is_corrupt_style(m.group(1)):
        mi = i_re.search(tag)
        italic = bool(mi and mi.group(1).strip() == '1')
        new_s = style_name(weight if weight is not None else 400, italic)
        stats[('style', m.group(1), new_s)] += 1
        tag = tag[:m.start(1)] + new_s + tag[m.end(1):]
    return tag


def fix_qgs_text(text):
    stats = Counter()
    new = TAG_RE.sub(lambda m: fix_tag(m.group(0), stats), text)
    return new, stats


def qgis_version(text):
    m = re.search(r'<qgis\b[^>]*\bversion="([^"]+)"', text[:4000])
    return m.group(1) if m else None


def _decode(data):
    return data.decode('utf-8', errors='surrogateescape')


def _encode(text):
    return text.encode('utf-8', errors='surrogateescape')


def fix_project_bytes(data, is_qgz):
    """Visszaad: (stats, javított bájtok vagy None, QGIS-verzió a fájlban)."""
    if not is_qgz:
        text = _decode(data)
        new, stats = fix_qgs_text(text)
        return stats, (_encode(new) if stats else None), qgis_version(text)

    with zipfile.ZipFile(io.BytesIO(data)) as zin:
        members = [(i, zin.read(i)) for i in zin.infolist()]
    total, texts, version = Counter(), {}, None
    for i, d in members:
        if not i.filename.lower().endswith('.qgs'):
            continue
        text = _decode(d)
        version = version or qgis_version(text)
        new, stats = fix_qgs_text(text)
        for k, v in stats.items():
            total[k] += v
        if stats:
            texts[i.filename] = new
    if not texts:
        return total, None, version

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as zout:
        for i, d in members:
            fixed = i.filename in texts
            zi = zipfile.ZipInfo(i.filename, date_time=time.localtime()[:6] if fixed else i.date_time)
            zi.compress_type = i.compress_type
            zi.external_attr = i.external_attr
            zi.create_system = i.create_system
            zout.writestr(zi, _encode(texts[i.filename]) if fixed else d)
    return total, buf.getvalue(), version


def fix_project_file(path):
    with open(path, 'rb') as f:
        data = f.read()
    return fix_project_bytes(data, path.lower().endswith('.qgz'))


def describe(stats, lang=None):
    """(összefoglaló mondat, részletes sorok listája) a felület nyelvén"""
    from .i18n import tr, weight_name
    weights = sum(v for k, v in stats.items() if k[0] == 'weight')
    styles = sum(v for k, v in stats.items() if k[0] == 'style')
    parts = []
    if weights:
        parts.append(tr('sum_weights', lang) % weights)
    if styles:
        parts.append(tr('sum_styles', lang) % styles)
    pcs = tr('pcs', lang)
    lines = []
    for k in sorted(stats, key=lambda k: (k[0] != 'weight', str(k[1]), str(k[2]))):
        if k[0] == 'weight':
            lines.append('fontWeight %d → %d (%s): %s'
                         % (k[1], k[2], weight_name(k[2], lang), pcs % stats[k]))
        else:
            lines.append('namedStyle "%s" → "%s": %s' % (k[1], k[2], pcs % stats[k]))
    return ', '.join(parts), lines
