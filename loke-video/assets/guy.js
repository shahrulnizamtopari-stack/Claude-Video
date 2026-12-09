// Narrator: a generic 2D office guy ("aku"), not a caricature of anyone real.
function guy({ pose = "down", face = "smile", sweat = false }) {
  const skin = "#e7b48c", skinD = "#c98f6a", shirt = "#f6f3ec", shirtD = "#d8d3c6", pants = "#28324c", hair = "#1a1410";
  const arms = {
    down: [["M132 282 Q100 360 108 440", [108, 452]], ["M268 282 Q300 360 292 440", [292, 452]]],
    letter: [["M132 282 Q100 360 108 440", [108, 452]], ["M268 282 Q336 300 352 222", [352, 210]]],
    up: [["M132 282 Q84 220 92 140", [92, 124]], ["M268 282 Q316 220 308 140", [308, 124]]],
  }[pose];
  const eyes = {
    smile: `<ellipse cx="168" cy="172" rx="13" ry="15" fill="#fff"/><ellipse cx="232" cy="172" rx="13" ry="15" fill="#fff"/><circle cx="170" cy="175" r="7" fill="#14110a"/><circle cx="234" cy="175" r="7" fill="#14110a"/>`,
    grin: `<path d="M154 176 Q168 160 182 176" stroke="#14110a" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M218 176 Q232 160 246 176" stroke="#14110a" stroke-width="7" fill="none" stroke-linecap="round"/>`,
    shock: `<ellipse cx="166" cy="170" rx="19" ry="23" fill="#fff"/><ellipse cx="234" cy="170" rx="19" ry="23" fill="#fff"/><circle cx="166" cy="172" r="5" fill="#14110a"/><circle cx="234" cy="172" r="5" fill="#14110a"/>`,
    nervous: `<ellipse cx="168" cy="172" rx="14" ry="16" fill="#fff"/><ellipse cx="232" cy="172" rx="14" ry="16" fill="#fff"/><circle cx="176" cy="172" r="7" fill="#14110a"/><circle cx="240" cy="172" r="7" fill="#14110a"/>`,
  }[face];
  const brows = {
    smile: `<path d="M150 146 Q168 138 186 146 M214 146 Q232 138 250 146" stroke="${hair}" stroke-width="7" fill="none" stroke-linecap="round"/>`,
    grin: `<path d="M150 144 Q168 134 186 144 M214 144 Q232 134 250 144" stroke="${hair}" stroke-width="7" fill="none" stroke-linecap="round"/>`,
    shock: `<path d="M146 132 Q166 120 186 132 M214 132 Q234 120 254 132" stroke="${hair}" stroke-width="7" fill="none" stroke-linecap="round"/>`,
    nervous: `<path d="M150 150 L184 140 M216 140 L250 150" stroke="${hair}" stroke-width="7" fill="none" stroke-linecap="round"/>`,
  }[face];
  const mouth = {
    smile: `<path d="M176 214 Q200 236 224 214" stroke="#7a3b2e" stroke-width="7" fill="none" stroke-linecap="round"/>`,
    grin: `<path d="M168 206 Q200 248 232 206 Z" fill="#7a3b2e"/><path d="M174 208 H226 L222 216 H178 Z" fill="#fff"/>`,
    shock: `<ellipse cx="200" cy="224" rx="15" ry="20" fill="#7a3b2e"/>`,
    nervous: `<path d="M170 222 Q177 214 184 222 T198 222 T212 222 T226 222" stroke="#7a3b2e" stroke-width="6" fill="none" stroke-linecap="round"/>`,
  }[face];
  const armSvg = arms.map(([d, [hx, hy]]) => `<path d="${d}" stroke="${shirtD}" stroke-width="40" fill="none" stroke-linecap="round"/><path d="${d}" stroke="${shirt}" stroke-width="32" fill="none" stroke-linecap="round"/><circle cx="${hx}" cy="${hy}" r="21" fill="${skin}"/>`).join("");
  const letter = pose === "letter" ? `<g transform="translate(330 120) rotate(12)"><rect width="110" height="140" rx="8" fill="#fff"/><rect x="16" y="22" width="78" height="10" rx="5" fill="#ff4d4f"/><rect x="16" y="46" width="70" height="8" rx="4" fill="#cfc9bb"/><rect x="16" y="64" width="60" height="8" rx="4" fill="#cfc9bb"/><rect x="16" y="82" width="74" height="8" rx="4" fill="#cfc9bb"/></g><circle cx="352" cy="210" r="21" fill="${skin}"/>` : "";
  const drops = sweat ? `<path d="M292 96 Q306 120 292 132 Q278 120 292 96 Z" fill="#7ee8ff"/><path d="M106 120 Q116 138 106 147 Q96 138 106 120 Z" fill="#7ee8ff"/>` : "";
  return `<svg viewBox="0 0 400 640" width="400" height="640">
    <ellipse cx="200" cy="626" rx="120" ry="14" fill="rgba(0,0,0,.45)"/>
    <rect x="148" y="440" width="46" height="170" rx="18" fill="${pants}"/><rect x="206" y="440" width="46" height="170" rx="18" fill="${pants}"/>
    <ellipse cx="166" cy="612" rx="36" ry="16" fill="#0b0f19"/><ellipse cx="234" cy="612" rx="36" ry="16" fill="#0b0f19"/>
    <path d="M124 300 Q124 252 172 246 H228 Q276 252 276 300 L282 470 H118 Z" fill="${shirt}"/>
    <path d="M118 456 H282 V476 H118 Z" fill="#1b2236"/>
    <rect x="182" y="222" width="36" height="34" fill="${skinD}"/>
    <path d="M172 246 L200 272 L228 246" fill="${shirtD}"/>
    <path d="M200 266 L188 280 L200 392 L212 280 Z" fill="#ffc531"/><path d="M190 262 H210 L206 282 H194 Z" fill="#e0a915"/>
    ${armSvg}${letter}
    <circle cx="118" cy="172" r="15" fill="${skinD}"/><circle cx="282" cy="172" r="15" fill="${skinD}"/>
    <ellipse cx="200" cy="168" rx="84" ry="90" fill="${skin}"/>
    <path d="M116 168 Q108 72 200 66 Q292 72 284 168 Q272 112 230 106 Q196 124 150 114 Q128 132 116 168 Z" fill="${hair}"/>
    <circle cx="150" cy="206" r="13" fill="#ff8a8a" opacity=".35"/><circle cx="250" cy="206" r="13" fill="#ff8a8a" opacity=".35"/>
    ${brows}${eyes}${mouth}${drops}
  </svg>`;
}
document.querySelectorAll(".char").forEach(el => { el.innerHTML = guy({ pose: el.dataset.pose, face: el.dataset.face, sweat: !!el.dataset.sweat }); });
