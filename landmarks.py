# -*- coding: utf-8 -*-
"""SVG-иллюстрации достопримечательностей США (оригинальные, упрощённые)."""
import math

def liberty(fill="#fff", stroke=None):
    """Статуя Свободы, бокс 120x300."""
    st = stroke or fill
    crown = "".join(
        f'<path d="M60 92 L{60+18*math.cos(math.radians(d)):.1f} {92+18*math.sin(math.radians(d)):.1f}" stroke="{st}" stroke-width="3" stroke-linecap="round"/>'
        for d in (-160, -133, -110, -90, -70, -47, -20))
    return (f'<g fill="{fill}">'
        '<rect x="0" y="262" width="120" height="38" rx="3"/><rect x="10" y="226" width="100" height="40" rx="2"/><rect x="22" y="204" width="76" height="24" rx="2"/>'
        '<path d="M34 206 L39 152 Q42 122 48 110 L72 110 Q78 122 80 150 L86 206 Z"/>'
        '<rect x="55" y="100" width="10" height="12"/><circle cx="60" cy="95" r="9"/>'
        '<path d="M68 114 L75 46 L84 47 L79 116 Z"/><rect x="76" y="36" width="9" height="12" rx="2"/>'
        '<path d="M72 34 h17 l-3 6 h-11 z"/><path d="M80.5 32 c-7-6-3-15 0-22 c4 7 8 14 0 22 z"/>'
        '<path d="M28 132 l13-5 l7 32 l-13 5 z"/></g>' + crown)

def empire(x, base, fill):
    """Эмпайр-стейт-билдинг, низ в base."""
    return (f'<g fill="{fill}" transform="translate({x} {base})">'
            '<rect x="-30" y="-150" width="60" height="150"/><rect x="-22" y="-185" width="44" height="40"/>'
            '<rect x="-14" y="-215" width="28" height="34"/><rect x="-8" y="-240" width="16" height="28"/>'
            '<rect x="-4" y="-262" width="8" height="24"/><rect x="-1.2" y="-300" width="2.4" height="40"/></g>')

def skyline(width=1440, height=260, fill="#fff"):
    """Панорама Нью-Йорка: статуя Свободы слева, Эмпайр-стейт в центре."""
    b = height
    blds = [(150,90),(185,140),(215,110),(250,170),(290,120),(320,200),(360,150),(395,230),(440,130),(480,180),
            (520,110),(555,160),(640,190),(680,130),(720,160),(760,120),(800,210),(845,150),(880,120),(915,175),
            (960,140),(1000,200),(1045,120),(1080,160),(1120,110),(1160,185),(1205,130),(1240,155),(1280,105),(1320,140),(1360,95),(1400,125),(1440,80)]
    rects, prev = [], 120
    for xr, h in blds:
        w = xr - prev
        rects.append(f'<rect x="{prev}" y="{b-h}" width="{w-4}" height="{h}" rx="2"/>')
        prev = xr
    # шпили / антенны
    spires = (f'<rect x="{395-24}" y="{b-262}" width="3" height="34"/><path d="M630 {b-190} l12-26 12 26z"/>'
              f'<path d="M790 {b-210} l16-30 16 30z"/><rect x="1000" y="{b-232}" width="3" height="34"/>')
    return (f'<g fill="{fill}">{"".join(rects)}{spires}</g>'
            + empire(600, b, fill)
            + f'<g transform="translate(18 {b-300})">{liberty(fill)}</g>')

def scene(kind):
    W, H = 360, 220
    if kind == "ny":
        return f'''<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice"><defs><linearGradient id="ny" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2563FF"/><stop offset="1" stop-color="#9AD8FF"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#ny)"/><circle cx="290" cy="60" r="26" fill="#FFD25A" opacity=".9"/>
<g transform="translate(0 135) scale(.25)" opacity=".8">{skyline(1440,260,"#1A3BA8").replace('<g transform="translate(18','<g display="none" transform="translate(18')}</g>
<rect y="196" width="{W}" height="24" fill="#1748E0" opacity=".6"/>
<g transform="translate(24 52) scale(.55)">{liberty("#0D1E5C")}</g></svg>'''
    if kind == "sf":
        cable = "M20 70 Q105 150 190 70 Q275 150 360 70"
        hangers = ""
        for x in range(28, 360, 12):
            seg0 = 20 if x <= 190 else 190
            t = (x - seg0) / 170
            y = 70 + 160 * t * (1 - t)
            hangers += f'<line x1="{x}" y1="{y:.0f}" x2="{x}" y2="150" stroke="#E8551F" stroke-width="1.4"/>'
        return f'''<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice"><defs><linearGradient id="sf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFB36B"/><stop offset="1" stop-color="#FFE3C2"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#sf)"/><path d="M0 150 Q60 120 120 140 T240 135 T360 130 V220 H0z" fill="#6FA8FF" opacity=".5"/>
<rect y="160" width="{W}" height="60" fill="#2563FF" opacity=".75"/>
<g stroke="#E8551F" fill="none" stroke-width="3"><path d="{cable}"/></g>{hangers}
<g fill="#D9481A"><rect x="90" y="40" width="10" height="150"/><rect x="110" y="40" width="10" height="150"/><rect x="90" y="60" width="30" height="6"/><rect x="90" y="95" width="30" height="6"/>
<rect x="260" y="40" width="10" height="150"/><rect x="280" y="40" width="10" height="150"/><rect x="260" y="60" width="30" height="6"/><rect x="260" y="95" width="30" height="6"/>
<rect x="0" y="148" width="{W}" height="9"/></g>
<path d="M0 120 Q90 100 180 118 T360 112" stroke="#fff" stroke-width="18" opacity=".35" fill="none" stroke-linecap="round"/></svg>'''
    if kind == "la":
        def palm(x, h, s=1):
            fr = "".join(f'<path d="M{x} {200-h} q{dx*0.5:.0f} {-18} {dx} {dy}" stroke="#0D1E5C" stroke-width="5" fill="none" stroke-linecap="round"/>' for dx, dy in [(-38,14),(-30,-6),(36,12),(30,-8),(-10,-22),(14,-22)])
            return f'<path d="M{x} 210 Q{x-8*s} {200-h/2} {x} {200-h}" stroke="#0D1E5C" stroke-width="6" fill="none"/>{fr}'
        return f'''<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice"><defs><linearGradient id="la" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF6B35"/><stop offset=".6" stop-color="#FFB36B"/><stop offset="1" stop-color="#FFE08A"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#la)"/><circle cx="180" cy="140" r="56" fill="#FFE08A"/>
<g fill="#FF8A50" opacity=".6">{"".join(f'<rect x="110" y="{150+i*10}" width="140" height="4"/>' for i in range(4))}</g>
<path d="M0 170 Q80 120 160 160 T360 150 V220H0z" fill="#E8551F" opacity=".55"/><rect y="190" width="{W}" height="30" fill="#2563FF" opacity=".7"/>
{palm(60,140)}{palm(95,105,-1)}{palm(300,150,-1)}</svg>'''
    if kind == "dc":
        cols = "".join(f'<rect x="{112+i*14}" y="150" width="6" height="34"/>' for i in range(10))
        return f'''<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice"><defs><linearGradient id="dc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4FB3FF"/><stop offset="1" stop-color="#D6EEFF"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#dc)"/><path d="M40 60 q10-16 28-8 q10-14 26 0 q16 0 14 14 H34 q-2-8 6-6z" fill="#fff" opacity=".8"/>
<g fill="#fff" stroke="#9FB6F0" stroke-width="1"><rect x="40" y="170" width="280" height="22"/><rect x="100" y="140" width="160" height="12"/><rect x="60" y="160" width="240" height="12"/>
<path d="M140 140 h80 v-14 h-80z"/><path d="M146 126 a34 44 0 0 1 68 0z"/><rect x="172" y="70" width="16" height="16"/><path d="M174 70 l6-14 6 14z"/></g>
<g fill="#D6E1FF">{cols}</g><g fill="#fff" stroke="#9FB6F0"><rect x="150" y="104" width="60" height="22"/></g>
<rect y="192" width="{W}" height="28" fill="#5CC98B" opacity=".55"/></svg>'''
    raise ValueError(kind)

CITIES = [
    ("ny", "Нью-Йорк", "Статуя Свободы, Манхэттен, Бродвей и деловые встречи"),
    ("sf", "Сан-Франциско", "Мост Золотые Ворота, Кремниевая долина, IT-конференции"),
    ("la", "Лос-Анджелес", "Голливуд, океан, пальмы и солнце круглый год"),
    ("dc", "Вашингтон", "Капитолий, музеи и международные организации"),
]

def eiffel(fill="#fff"):
    """Эйфелева башня, бокс 120x300."""
    return (f'<g fill="{fill}">'
            '<path d="M57 0h6l2 30 5 70 9 60 12 60 29 80H92c-6-26-18-40-32-40s-26 14-32 40H0l29-80 12-60 9-60 5-70z"/>'
            '<rect x="40" y="96" width="40" height="8" rx="2"/><rect x="30" y="156" width="60" height="9" rx="2"/>'
            '<rect x="16" y="214" width="88" height="10" rx="2"/></g>')

def bigben(fill="#fff"):
    """Часовая башня Вестминстера, бокс 120x300."""
    return (f'<g fill="{fill}">'
            '<rect x="38" y="120" width="44" height="180"/><rect x="34" y="84" width="52" height="40" rx="2"/>'
            '<rect x="40" y="62" width="40" height="24"/><path d="M38 64 L60 4 L82 64z"/><rect x="58.5" y="-6" width="3" height="14"/>'
            '<rect x="30" y="292" width="60" height="8"/></g>'
            '<circle cx="60" cy="104" r="14" fill="#2563FF" opacity=".55"/>'
            '<path d="M60 104 V95 M60 104 H67" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>')

LANDMARK = {"usa": liberty, "schengen": eiffel, "uk": bigben}

def skyline_eu(width=1440, height=300, fill="#fff"):
    """Европейская панорама: Биг-Бен слева, Эйфелева башня справа."""
    base = skyline(width, height, fill)
    # убрать статую Свободы и Эмпайр-стейт из американской панорамы
    import re
    base = re.sub(r'<g fill="[^"]+" transform="translate\(600 [^)]*\)">.*?</g>', '', base, count=1, flags=re.S)
    base = re.sub(r'<g transform="translate\(18 [^)]*\)">.*$', '', base, flags=re.S)
    return (base + f'<g transform="translate(260 {height-300})">{bigben(fill)}</g>'
                 + f'<g transform="translate(980 {height-300})">{eiffel(fill)}</g>')

def brandenburg(fill="#fff", hole="#2563FF"):
    """Бранденбургские ворота, бокс 120x300 (занимает низ)."""
    cols = "".join(f'<rect x="{8+i*20}" y="196" width="9" height="96"/>' for i in range(6))
    return (f'<g fill="{fill}"><rect x="0" y="290" width="120" height="10"/>{cols}'
            '<rect x="0" y="178" width="120" height="20"/><rect x="30" y="158" width="60" height="22"/>'
            '<path d="M48 158 l6-16 h12 l6 16z"/><circle cx="60" cy="138" r="5"/></g>')

def colosseum(fill="#fff", hole="#2563FF"):
    """Колизей, бокс 120x300 (занимает низ)."""
    arches = "".join(f'<rect x="{6+c*14}" y="{196+r*30}" width="8" height="18" rx="4" fill="{hole}" opacity=".55"/>' for r in range(3) for c in range(8) if not (r == 0 and c > 5))
    return (f'<g fill="{fill}"><path d="M0 300 V200 Q0 182 30 178 L92 172 L92 190 L110 188 L106 210 L120 214 V300z"/></g>{arches}')

def belem(fill="#fff", hole="#2563FF"):
    """Башня Белен, бокс 120x300."""
    cren = "".join(f'<rect x="{34+i*9}" y="102" width="5" height="8"/>' for i in range(6))
    return (f'<g fill="{fill}"><rect x="6" y="222" width="108" height="78"/>'
            + "".join(f'<rect x="{6+i*12}" y="214" width="6" height="9"/>' for i in range(9)) +
            f'<rect x="34" y="110" width="52" height="114"/>{cren}'
            '<rect x="46" y="70" width="28" height="34"/><path d="M44 70 L60 50 L76 70z"/>'
            '<rect x="26" y="196" width="10" height="20"/><path d="M24 196 q7-12 14 0z"/>'
            '<rect x="84" y="196" width="10" height="20"/><path d="M82 196 q7-12 14 0z"/></g>'
            f'<rect x="54" y="140" width="12" height="20" rx="6" fill="{hole}" opacity=".55"/>'
            f'<rect x="54" y="250" width="12" height="26" rx="6" fill="{hole}" opacity=".55"/>')

LANDMARK.update({"de": brandenburg, "it": colosseum, "fr": eiffel, "pt": belem, "eu": eiffel})

def world_skyline(width=1440, height=300, fill="#fff"):
    """Панорама с символами США и Европы."""
    lows = "".join(f'<rect x="{x}" y="{height-h}" width="{w}" height="{h}" rx="2"/>' for x, w, h in
                   [(130,34,70),(168,26,100),(330,40,80),(374,22,120),(540,30,90),(574,40,60),(690,26,80),
                    (860,36,70),(900,24,110),(1060,30,80),(1094,28,60),(1250,34,90),(1290,24,70),(1400,40,60)])
    pos = [(liberty,10,1.0),(bigben,210,1.0),(eiffel,420,1.0),(brandenburg,600,1.3),(colosseum,760,1.35),(belem,960,1.0),(None,0,0)]
    out = f'<g fill="{fill}">{lows}</g>'
    for fn, x, sc in pos:
        if fn is None: continue
        out += f'<g transform="translate({x} {height-300*sc}) scale({sc})">{fn(fill) if fn in (liberty, eiffel, bigben) else fn(fill, "none")}</g>'
    out += empire(1180, height, fill)
    return out

def mini_scene(region, c1, c2):
    fn = LANDMARK[region]
    inner = fn("#ffffff") if fn in (liberty, eiffel, bigben) else fn("#ffffff", c1)
    return (f'<svg viewBox="0 0 360 220" preserveAspectRatio="xMidYMax slice"><defs><linearGradient id="g{region}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
            f'<rect width="360" height="220" fill="url(#g{region})"/><circle cx="290" cy="56" r="26" fill="#FFD25A" opacity=".85"/>'
            '<path d="M40 60 q10-16 28-8 q10-14 26 0 q16 0 14 14 H34 q-2-8 6-6z" fill="#fff" opacity=".35"/>'
            + (f'<g transform="translate(102 -185) scale(1.3)">{inner}</g>' if region in ("de","it") else f'<g transform="translate(120 10) scale(.7)">{inner}</g>')+
            ''
            '<path d="M0 205 Q90 190 180 204 T360 200 V220 H0z" fill="#fff" opacity=".25"/></svg>')
