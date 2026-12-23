"""Generate the original vector illustrations used by the sample library."""
from pathlib import Path
import math

STATIC = Path(__file__).resolve().parents[1] / "static"
ART = STATIC / "art"
ART.mkdir(parents=True, exist_ok=True)

def scene(name, colors, drawing):
    sky, horizon, ink = colors
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 285">
<defs>
 <linearGradient id="sky" x2="0.12" y2="1"><stop stop-color="{sky}"/><stop offset="1" stop-color="{horizon}"/></linearGradient>
 <linearGradient id="shade" x2="0" y2="1"><stop stop-color="#ffffff" stop-opacity=".13"/><stop offset="1" stop-color="{ink}" stop-opacity=".22"/></linearGradient>
 <pattern id="grain" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="1" cy="2" r=".55" fill="#fff" opacity=".22"/><circle cx="5" cy="5" r=".45" fill="{ink}" opacity=".22"/></pattern>
</defs>
<path fill="url(#sky)" d="M0 0h480v285H0z"/>
{drawing}
<path fill="url(#grain)" opacity=".5" d="M0 0h480v285H0z" pointer-events="none"/>
</svg>'''
    (ART / (name + ".svg")).write_text(svg, encoding="utf-8")

scene("airplane", ("#327f9f", "#bce2d6", "#173d50"), '''
<circle cx="379" cy="61" r="31" fill="#ffe6ae"/>
<path d="M0 178 52 149 89 163 144 124 205 161 256 136 313 165 372 141 430 155 480 132v153H0Z" fill="#6aafb4"/>
<path d="m0 205 58-31 47 13 56-32 57 25 55-23 67 26 65-29 75 20v111H0Z" fill="#397c91"/>
<path d="M0 230 68 209 132 221 205 193 270 214 344 194 410 207 480 188v97H0Z" fill="#285b75"/>
<g fill="#e4f3df" opacity=".67"><path d="M16 62q9-13 24-8 9-13 24-3 9 1 13 11H16Z"/><path d="M278 100q9-10 20-6 10-13 23-3 8 1 12 9Z"/></g>
<g transform="translate(58 61) rotate(-8 180 70)">
 <path d="m142 66 55-51 14 1-22 53Z" fill="#d4e8db" stroke="#294e5d" stroke-width="2"/>
 <path d="m40 62-15-34 17 1 34 35Z" fill="#e56750" stroke="#294e5d" stroke-width="2"/>
 <path d="M23 64 215 57q45-2 71 14-7 10-32 14L59 88 22 76Z" fill="#f4f2db" stroke="#294e5d" stroke-width="2"/>
 <path d="M31 78 264 75l-12 9L62 88Z" fill="#d7644b"/>
 <path d="m130 78 60 2-45 44-19 1 22-40-35 1Z" fill="#a5c6c5" stroke="#294e5d" stroke-width="2"/>
 <path d="m244 61 15 2 12 8-29-1Z" fill="#285369"/>
 <g fill="#31596b"><circle cx="91" cy="69" r="2.5"/><circle cx="103" cy="69" r="2.5"/><circle cx="115" cy="69" r="2.5"/><circle cx="127" cy="69" r="2.5"/><circle cx="139" cy="69" r="2.5"/><circle cx="151" cy="69" r="2.5"/><circle cx="163" cy="69" r="2.5"/><circle cx="175" cy="69" r="2.5"/><circle cx="187" cy="69" r="2.5"/><circle cx="199" cy="69" r="2.5"/></g>
</g>''')

scene("ship", ("#743b65", "#f7a96e", "#392d50"), '''
<circle cx="309" cy="91" r="45" fill="#ffd48a"/>
<path d="M0 153 59 139 102 149 157 126 214 147 272 136 332 150 397 132 480 145v140H0Z" fill="#a36677"/>
<path d="M0 161q65-9 120 0t125-1 123 0 112-4v129H0Z" fill="#555778"/>
<path d="M0 198q64-10 130 0t130 0 120-4 100-2v93H0Z" fill="#373e65"/>
<g stroke="#e9aa86" stroke-width="2" fill="none" opacity=".55"><path d="M14 176h60m20 8h43m187-12h68m-26 16h85M26 214h85m31 18h58m105-19h85m-20 30h70M4 255h89m25 14h72m87-8h80"/></g>
<g transform="translate(88 25)">
 <path d="M35 160h220l-28 26H64Z" fill="#332f50" stroke="#292b48" stroke-width="2"/>
 <path d="M49 163h190l-10 8H57Z" fill="#e9a36f"/>
 <path d="M146 10v151M82 44v116M205 48v112" stroke="#473550" stroke-width="4"/>
 <path d="M140 18 91 143h49Z" fill="#f6d7a5" stroke="#975c65" stroke-width="1.5"/>
 <path d="m152 26 50 117h-50Z" fill="#ffdfae" stroke="#975c65" stroke-width="1.5"/>
 <path d="m77 55-34 94h34Z" fill="#eab890"/><path d="m210 60 35 91h-35Z" fill="#f5c39b"/>
 <path d="M146 11 163 15l-17 6Z" fill="#dc6959"/>
 <g stroke="#c58a76" fill="none" opacity=".7"><path d="m130 55-32 80m34-58-23 58m47-89 32 88m-33-66 21 64"/></g>
</g>''')

scene("bird", ("#4e7264", "#c5d49b", "#244936"), '''
<g fill="#668b6a" opacity=".7"><path d="M0 66q25-35 59 0 22-25 48-3 20-12 40 6v216H0Z"/><path d="M326 56q27-24 45 0 30-32 60-4 22-23 49-6v239H326Z"/></g>
<g fill="none" stroke="#436b50" stroke-width="4" opacity=".8"><path d="M22 285Q61 171 16 15M438 285Q414 153 475 11M87 285Q97 168 67 95"/></g>
<g fill="#71945c"><ellipse cx="24" cy="52" rx="10" ry="27" transform="rotate(-39 24 52)"/><ellipse cx="48" cy="99" rx="10" ry="29" transform="rotate(43 48 99)"/><ellipse cx="443" cy="79" rx="12" ry="30" transform="rotate(42 443 79)"/><ellipse cx="424" cy="124" rx="12" ry="30" transform="rotate(-42 424 124)"/></g>
<path d="M0 223q123-36 227-18t253-13" fill="none" stroke="#594b37" stroke-width="12"/>
<path d="M0 219q123-36 227-18t253-13" fill="none" stroke="#927753" stroke-width="3"/>
<g transform="translate(120 26)">
 <path d="m94 131-44 83 68-66Z" fill="#35688a" stroke="#294d5a" stroke-width="2"/>
 <path d="M72 120q-8-35 23-67 14-33 46-29 28 3 34 28 16 18 7 44-9 38-48 52-42 8-62-28Z" fill="#30a39b" stroke="#315c58" stroke-width="2"/>
 <path d="M139 69q22-1 34 12-3 44-48 61-19-1-30-14Z" fill="#e8b059"/>
 <path d="M76 102q11-28 48-36 17 14 11 36-11 27-56 39Z" fill="#39769a" stroke="#315c70" stroke-width="2"/>
 <g stroke="#83bbc1" fill="none" stroke-width="2"><path d="m82 122 44-40m-41 48 42-36m-34 39 31-28"/></g>
 <path d="M157 48q25-6 38 13l-21 8-19-4Z" fill="#e09a55" stroke="#644d40" stroke-width="2"/>
 <circle cx="151" cy="44" r="5" fill="#f4e6b8"/><circle cx="152" cy="44" r="2.5" fill="#263b38"/>
 <path d="m107 146 4 16m16-17 2 15m-25 2h12m8-2h12" stroke="#5e4e3e" stroke-width="3" fill="none"/>
</g>''')

scene("automobile", ("#4e8f9b", "#f0ca94", "#614537"), '''
<circle cx="375" cy="59" r="31" fill="#ffe2a5"/>
<path d="M0 138 52 112 98 125 151 88 198 117 247 104 306 130 367 103 421 124 480 100v185H0Z" fill="#b88463"/>
<path d="M0 164 77 139 131 154 200 130 262 149 328 133 403 145 480 126v159H0Z" fill="#d4a375"/>
<path d="M0 188q105-27 211-13t269-13v123H0Z" fill="#b6845b"/>
<path d="m0 227 480-41v69L0 285Z" fill="#655b51"/>
<path d="m0 249 480-42" stroke="#e4c28d" stroke-width="3" stroke-dasharray="29 18"/>
<g transform="translate(58 94)">
 <ellipse cx="179" cy="120" rx="160" ry="12" fill="#423c37" opacity=".4"/>
 <path d="M24 79 55 61l51-9 34-32q11-10 30-10h55q17 1 33 17l32 31 36 11q15 7 16 22l-8 17H19L8 98Z" fill="#c95436" stroke="#683e34" stroke-width="3"/>
 <path d="m110 53 35-33q6-5 24-5h52q11 0 21 12l25 29Z" fill="#284b58" stroke="#633c34" stroke-width="3"/>
 <path d="m166 18-9 36m66-36 18 37" stroke="#e6a075" stroke-width="4"/>
 <path d="m12 82 311-8 13 12-323 12Z" fill="#e27c4b"/>
 <path d="M110 64h144m-132 4-6 31h132l-4-33" fill="none" stroke="#9b4430" stroke-width="2"/>
 <path d="M18 78h22l-5 10H12m299-14 22 4 6 10-24-3Z" fill="#f8dca0"/>
 <g fill="#323c3c" stroke="#4c3831" stroke-width="3"><circle cx="75" cy="103" r="23"/><circle cx="274" cy="100" r="23"/></g>
 <g fill="#b3b5a2" stroke="#727e75" stroke-width="3"><circle cx="75" cy="103" r="12"/><circle cx="274" cy="100" r="12"/></g>
</g>''')

scene("deer", ("#555d87", "#e9ae9a", "#263b56"), '''
<circle cx="107" cy="74" r="29" fill="#f4d7b3"/>
<path d="M0 151 62 104 98 127 161 63 208 119 255 85 319 129 371 74 424 119 480 89v196H0Z" fill="#85849e"/>
<path d="m115 111 46-48 43 53-42-26Z M331 117l40-43 49 42-46-24Z" fill="#d0b7b3"/>
<path d="M0 183 60 144 114 164 187 130 247 163 302 139 371 163 433 133 480 147v138H0Z" fill="#5a6686"/>
<path d="M0 214q98-40 204-20t276-24v115H0Z" fill="#3c526e"/>
<path d="M0 251q88-28 200-16t280-17v67H0Z" fill="#293f56"/>
<g transform="translate(148 105)" fill="#223847" stroke="#223847" stroke-linejoin="round">
 <path d="M20 75q22-25 61-19l38-9 15-30 18 4 10 12-14 11-12 34-16 15-3 39h-8l-2-37-21 1-13 37h-8l7-39-24-8-11 42h-7l4-48-14 24-7-3Z"/>
 <path d="m137 22-12-13-7-2 9 15m17-3 4-15 11-6-5 17Z"/>
 <g fill="none" stroke-width="3" stroke-linecap="round"><path d="m135 20-8-18-12-12m12 14-3-14m6 22-14-7m27 13 11-17 12-10m-10 12 3-14m-8 22 15-8"/></g>
</g>
<g stroke="#748394" opacity=".5"><path d="m22 261 4-10 2 9m42-10 4-9 2 9m272-13 4-12 3 11m60 5 6-11 2 9"/></g>''')

scene("horse", ("#6e9eaa", "#e7d5a0", "#405440"), '''
<circle cx="358" cy="62" r="31" fill="#f6e3aa"/>
<path d="M0 144 61 108 115 132 182 102 242 132 307 107 372 126 426 102 480 117v168H0Z" fill="#9eae86"/>
<path d="M0 168q70-34 153-17t147-7 180 5v136H0Z" fill="#83965e"/>
<path d="M0 209q95-25 181-12t167-11 132-6v105H0Z" fill="#657e4a"/>
<path d="M0 251q115-31 233-16t247-12v62H0Z" fill="#526b42"/>
<g transform="translate(100 60)">
 <ellipse cx="140" cy="171" rx="108" ry="9" fill="#3e533b" opacity=".5"/>
 <path d="M53 89q-19 4-25 23-9 24-26 26 23 5 37-15l20-20" fill="#4b352a"/>
 <path d="M50 87q25-17 65-12l36-7 20-41 17-10 22 8 17 21-7 13-27-7-18 36-13 23-5 22 24 21-5 8-35-19-6-35-38 1-24 25-16 23-10-4 13-32 16-22-22 5Z" fill="#a86338" stroke="#533d2d" stroke-width="2.5"/>
 <path d="m174 28-13 27-15 18 9 5 19-22 14-33Z" fill="#51382c"/>
 <path d="m184 22 0-15 9 11 9-12 1 19Z" fill="#855034" stroke="#533d2d" stroke-width="2"/>
 <path d="m95 114-8 28 8 22-8 3-13-24 2-22m61-2 5 29-10 21-8-3 6-22-7-22" fill="#955333" stroke="#533d2d" stroke-width="2"/>
 <circle cx="201" cy="34" r="2.6" fill="#312a25"/>
 <path d="m210 47 10 1" stroke="#714733" stroke-width="2"/>
 </g>
<g stroke="#a9ad73" stroke-width="2" opacity=".6"><path d="m17 270 4-9 2 8m32-15 4-9 2 8m295 8 5-11 2 10m68-16 4-10 2 9"/></g>''')

# An optical illustration for the workspace banner.
cx, cy = 300, 155
parts = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 310">
<defs>
 <radialGradient id="glow"><stop stop-color="#8af4c4" stop-opacity=".32"/><stop offset=".53" stop-color="#4cd4a3" stop-opacity=".12"/><stop offset="1" stop-color="#2c9f82" stop-opacity="0"/></radialGradient>
 <radialGradient id="glass" cx=".35" cy=".3"><stop stop-color="#bef9d9"/><stop offset=".13" stop-color="#6adcb0"/><stop offset=".34" stop-color="#267b69"/><stop offset=".6" stop-color="#144c47"/><stop offset=".83" stop-color="#0d3335"/><stop offset="1" stop-color="#122c30"/></radialGradient>
</defs><ellipse cx="300" cy="155" rx="215" ry="155" fill="url(#glow)"/>''']
parts.append('<g transform="rotate(-20 300 155)" fill="none">')
for i in range(32):
    r = 48 + i*3.4
    parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{r:.1f}" ry="{r*.70:.1f}" stroke="#8ae5b5" stroke-width="{1.2 if i%5==0 else .7}" opacity="{.7-i*.012:.2f}"/>')
for i in range(100):
    a = i*math.tau/100
    x1, y1 = cx+91*math.cos(a), cy+64*math.sin(a)
    x2, y2 = cx+154*math.cos(a), cy+108*math.sin(a)
    parts.append(f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="#8ce4b7" stroke-width=".6" opacity=".35"/>')
parts.append('''<ellipse cx="300" cy="155" rx="51" ry="36" fill="url(#glass)" stroke="#9af1c4" stroke-width="2"/>
<ellipse cx="300" cy="155" rx="41" ry="29" stroke="#7cdbab" opacity=".65"/>
<ellipse cx="300" cy="155" rx="29" ry="20" stroke="#4da78f" opacity=".7"/>
<path d="M266 150q8-18 30-22" stroke="#d3ffe2" stroke-width="2.5" opacity=".85"/>
</g><g stroke="#a1efbf" fill="none" opacity=".5"><path d="M88 82h25m-12-12v24M460 231h25m-12-12v24M430 39h13m-6-6v12"/><circle cx="101" cy="82" r="8"/><circle cx="473" cy="231" r="8"/></g></svg>''')
(STATIC / "lens.svg").write_text("".join(parts), encoding="utf-8")
