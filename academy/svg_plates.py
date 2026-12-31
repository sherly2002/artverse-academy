"""
High-craft monochrome museum-grade SVG teaching plates for ARTVERSE.
Served dynamically at /plates/<plate_key>.svg so every lesson, reference,
course card, material guide, and art history entry has crisp, fast,
zero-dependency visual instruction graphics in a classic B&W atelier aesthetic.
"""

import html


def _wrap(title: str, subtitle: str, body: str, width: int = 800, height: int = 520, badge: str = "PLATE") -> str:
    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)
    safe_badge = html.escape(badge)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <defs>
    <pattern id="paperGrain" width="16" height="16" patternUnits="userSpaceOnUse">
      <rect width="16" height="16" fill="#faf9f6"/>
      <circle cx="3" cy="4" r="0.6" fill="#e5e2dc"/>
      <circle cx="11" cy="12" r="0.5" fill="#e8e5df"/>
      <circle cx="14" cy="3" r="0.4" fill="#e2dfd8"/>
    </pattern>
    <pattern id="hatch45" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <line x1="0" y1="0" x2="0" y2="8" stroke="#262626" stroke-width="0.9" stroke-opacity="0.32"/>
    </pattern>
    <pattern id="hatchCross" width="7" height="7" patternUnits="userSpaceOnUse">
      <path d="M0,7 L7,0 M0,0 L7,7" stroke="#1a1a1a" stroke-width="0.65" stroke-opacity="0.28"/>
    </pattern>
    <radialGradient id="sphereGrad" cx="34%" cy="30%" r="68%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="28%" stop-color="#e5e5e5"/>
      <stop offset="56%" stop-color="#9e9e9e"/>
      <stop offset="76%" stop-color="#383838"/>
      <stop offset="90%" stop-color="#222222"/>
      <stop offset="100%" stop-color="#6b6b6b"/>
    </radialGradient>
    <linearGradient id="cylGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#c9c9c9"/>
      <stop offset="24%" stop-color="#ffffff"/>
      <stop offset="48%" stop-color="#d4d4d4"/>
      <stop offset="72%" stop-color="#3d3d3d"/>
      <stop offset="88%" stop-color="#252525"/>
      <stop offset="100%" stop-color="#6e6e6e"/>
    </linearGradient>
    <linearGradient id="washGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#171717" stop-opacity="0.88"/>
      <stop offset="45%" stop-color="#666666" stop-opacity="0.52"/>
      <stop offset="100%" stop-color="#f2f0ec" stop-opacity="0.1"/>
    </linearGradient>
    <filter id="softBlur">
      <feGaussianBlur stdDeviation="5"/>
    </filter>
  </defs>
  <rect width="{width}" height="{height}" fill="url(#paperGrain)"/>
  <rect x="18" y="18" width="{width-36}" height="{height-36}" fill="none" stroke="#181818" stroke-width="1.2"/>
  <rect x="24" y="24" width="{width-48}" height="{height-48}" fill="none" stroke="#a3a3a3" stroke-width="0.6"/>
  <text x="44" y="54" font-family="Georgia, 'Times New Roman', serif" font-size="11" letter-spacing="3.5" fill="#737373">{safe_badge}</text>
  <text x="44" y="80" font-family="Georgia, 'Times New Roman', serif" font-size="24" font-weight="bold" fill="#141414">{safe_title}</text>
  <text x="{width-44}" y="54" text-anchor="end" font-family="ui-sans-serif, system-ui, sans-serif" font-size="10" letter-spacing="2" fill="#737373">ARTVERSE ACADEMY</text>
  <line x1="44" y1="94" x2="{width-44}" y2="94" stroke="#181818" stroke-width="0.8"/>
  {body}
  <line x1="44" y1="{height-54}" x2="{width-44}" y2="{height-54}" stroke="#d4d4d4" stroke-width="0.8"/>
  <text x="44" y="{height-36}" font-family="ui-sans-serif, system-ui, sans-serif" font-size="11" fill="#525252">{safe_subtitle}</text>
</svg>'''


def _plate_shading_sphere() -> str:
    body = '''
    <ellipse cx="470" cy="366" rx="145" ry="26" fill="#222" opacity="0.32" filter="url(#softBlur)"/>
    <path d="M350,350 Q480,382 615,356 Q560,336 420,334 Z" fill="url(#hatchCross)" opacity="0.7"/>
    <circle cx="330" cy="252" r="118" fill="url(#sphereGrad)" stroke="#171717" stroke-width="1.2"/>
    <path d="M212,240 A118,118 0 0,0 448,252" fill="none" stroke="#171717" stroke-width="0.6" stroke-dasharray="4 4" opacity="0.5"/>
    <!-- Light ray arrow -->
    <g stroke="#171717" stroke-width="1.4" fill="none">
      <line x1="120" y1="122" x2="215" y2="174"/>
      <polygon points="218,176 205,175 211,165" fill="#171717"/>
    </g>
    <text x="72" y="122" font-family="ui-sans-serif,sans-serif" font-size="11" font-weight="bold" fill="#171717">KEY LIGHT</text>
    <!-- Callouts -->
    <g font-family="ui-sans-serif,sans-serif" font-size="11" fill="#171717">
      <line x1="286" y1="192" x2="545" y2="132" stroke="#525252" stroke-width="0.9"/>
      <circle cx="286" cy="192" r="3" fill="#171717"/>
      <text x="553" y="136" font-weight="bold">1. Highlight</text>
      <text x="553" y="150" fill="#525252" font-size="10">Direct reflection of light</text>

      <line x1="336" y1="224" x2="545" y2="188" stroke="#525252" stroke-width="0.9"/>
      <circle cx="336" cy="224" r="3" fill="#171717"/>
      <text x="553" y="192" font-weight="bold">2. Midtone / Halftone</text>
      <text x="553" y="206" fill="#525252" font-size="10">True local value turning away</text>

      <line x1="386" y1="278" x2="545" y2="246" stroke="#525252" stroke-width="0.9"/>
      <circle cx="386" cy="278" r="3" fill="#171717"/>
      <text x="553" y="250" font-weight="bold">3. Core Shadow</text>
      <text x="553" y="264" fill="#525252" font-size="10">Darkest band along terminator</text>

      <line x1="406" y1="322" x2="545" y2="300" stroke="#525252" stroke-width="0.9"/>
      <circle cx="406" cy="322" r="3" fill="#171717"/>
      <text x="553" y="304" font-weight="bold">4. Reflected Light</text>
      <text x="553" y="318" fill="#525252" font-size="10">Bounce light from table plane</text>

      <line x1="510" y1="364" x2="555" y2="394" stroke="#525252" stroke-width="0.9"/>
      <circle cx="510" cy="364" r="3" fill="#171717"/>
      <text x="562" y="396" font-weight="bold">5. Cast Shadow</text>
      <text x="562" y="410" fill="#525252" font-size="10">Occlusion darkest at contact edge</text>
    </g>
    <!-- Mini value scale -->
    <g transform="translate(66,408)">
      <text x="0" y="-8" font-family="ui-sans-serif,sans-serif" font-size="10" letter-spacing="1.5" fill="#525252">9-STEP VALUE REFERENCE</text>
      ''' + "".join(
        f'<rect x="{i*42}" y="0" width="42" height="26" fill="rgb({v},{v},{v})" stroke="#171717" stroke-width="0.6"/>'
        f'<text x="{i*42+21}" y="40" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="9" fill="#525252">{i+1}</text>'
        for i, v in enumerate([255, 226, 196, 166, 134, 102, 70, 42, 16])
    ) + '</g>'
    return _wrap("Light & Shadow on a Sphere", "Observe the terminator, core shadow, reflected bounce light, and occlusion edge.", body, badge="FUNDAMENTALS · VALUE")


def _plate_loomis_head() -> str:
    body = '''
    <!-- Step 1: Sphere -->
    <g transform="translate(130,248)">
      <circle cx="0" cy="0" r="76" fill="#fff" stroke="#181818" stroke-width="1.5"/>
      <line x1="-90" y1="0" x2="90" y2="0" stroke="#737373" stroke-dasharray="4 3"/>
      <line x1="0" y1="-90" x2="0" y2="90" stroke="#737373" stroke-dasharray="4 3"/>
      <ellipse cx="0" cy="0" rx="76" ry="18" fill="none" stroke="#181818" stroke-width="0.9"/>
      <text x="0" y="138" text-anchor="middle" font-family="Georgia,serif" font-size="13" font-weight="bold" fill="#181818">1. Cranial Sphere</text>
      <text x="0" y="156" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" fill="#525252">Establish tilt &amp; centerline</text>
    </g>
    <!-- Step 2: Side Slices & Thirds -->
    <g transform="translate(390,248)">
      <circle cx="0" cy="0" r="76" fill="#fff" stroke="#181818" stroke-width="1.5"/>
      <ellipse cx="52" cy="0" rx="24" ry="52" fill="#f0efeb" stroke="#181818" stroke-width="1.3"/>
      <line x1="52" y1="-52" x2="52" y2="52" stroke="#525252" stroke-width="0.8"/>
      <line x1="28" y1="0" x2="76" y2="0" stroke="#525252" stroke-width="0.8"/>
      <!-- Brow, Hairline, Nose lines -->
      <path d="M-74,-38 Q0,-30 68,-38" fill="none" stroke="#181818" stroke-width="0.9" stroke-dasharray="3 3"/>
      <path d="M-76,0 Q0,8 52,0" fill="none" stroke="#181818" stroke-width="1.2"/>
      <path d="M-66,38 Q0,44 62,38" fill="none" stroke="#181818" stroke-width="0.9" stroke-dasharray="3 3"/>
      <text x="-84" y="-34" text-anchor="end" font-family="ui-sans-serif,sans-serif" font-size="9" fill="#525252">Hairline</text>
      <text x="-84" y="4" text-anchor="end" font-family="ui-sans-serif,sans-serif" font-size="9" fill="#181818" font-weight="bold">Brow</text>
      <text x="-84" y="42" text-anchor="end" font-family="ui-sans-serif,sans-serif" font-size="9" fill="#525252">Nose Base</text>
      <text x="0" y="138" text-anchor="middle" font-family="Georgia,serif" font-size="13" font-weight="bold" fill="#181818">2. Flatten Sides &amp; Thirds</text>
      <text x="0" y="156" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" fill="#525252">Slice 1/6 off each temple plane</text>
    </g>
    <!-- Step 3: Jaw & Features -->
    <g transform="translate(650,248)">
      <path d="M-54,-46 C-56,-82 56,-82 56,-40 C58,0 56,36 42,68 L14,104 L-12,108 L-42,76 C-56,42 -58,2 -54,-46 Z" fill="#fff" stroke="#181818" stroke-width="1.7"/>
      <ellipse cx="44" cy="-2" rx="13" ry="42" fill="#f3f2ee" stroke="#737373" stroke-width="0.9"/>
      <path d="M-2,-76 L-4,106" fill="none" stroke="#181818" stroke-width="0.9" stroke-dasharray="4 3"/>
      <line x1="-54" y1="-2" x2="44" y2="-2" stroke="#181818" stroke-width="0.9"/>
      <line x1="-52" y1="34" x2="44" y2="34" stroke="#737373" stroke-width="0.8"/>
      <line x1="-38" y1="68" x2="36" y2="68" stroke="#737373" stroke-width="0.8"/>
      <!-- Simplified eyes, nose, lips -->
      <path d="M-34,10 Q-20,3 -8,10 Q-20,16 -34,10 Z" fill="none" stroke="#181818" stroke-width="1.2"/>
      <path d="M6,10 Q20,3 34,10 Q20,16 6,10 Z" fill="none" stroke="#181818" stroke-width="1.2"/>
      <path d="M-4,4 L-10,33 L6,35" fill="none" stroke="#181818" stroke-width="1.3"/>
      <path d="M-20,56 Q-3,51 14,56 Q-3,64 -20,56 Z" fill="url(#hatch45)" stroke="#181818" stroke-width="1.1"/>
      <path d="M38,4 Q54,-4 50,24 Q46,38 38,34" fill="none" stroke="#181818" stroke-width="1.2"/>
      <text x="0" y="138" text-anchor="middle" font-family="Georgia,serif" font-size="13" font-weight="bold" fill="#181818">3. Jaw &amp; Feature Map</text>
      <text x="0" y="156" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" fill="#525252">Equal thirds + chin drop</text>
    </g>
    <!-- Connectors -->
    <g stroke="#181818" stroke-width="1.3" fill="none">
      <line x1="226" y1="248" x2="282" y2="248"/><polygon points="286,248 278,243 278,253" fill="#181818"/>
      <line x1="486" y1="248" x2="564" y2="248"/><polygon points="568,248 560,243 560,253" fill="#181818"/>
    </g>'''
    return _wrap("Loomis Head Construction Method", "Step-by-step proportional armature for front, three-quarter, and profile head angles.", body, badge="PORTRAIT MASTER ACADEMY")


def _plate_perspective() -> str:
    body = '''
    <!-- Horizon line -->
    <line x1="44" y1="252" x2="756" y2="252" stroke="#181818" stroke-width="1.4" stroke-dasharray="7 4"/>
    <text x="52" y="242" font-family="ui-sans-serif,sans-serif" font-size="10" letter-spacing="1.5" fill="#181818">HORIZON / EYE LEVEL</text>
    <!-- Two vanishing points -->
    <circle cx="96" cy="252" r="5" fill="#181818"/>
    <text x="96" y="274" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" font-weight="bold" fill="#181818">VP 1</text>
    <circle cx="704" cy="252" r="5" fill="#181818"/>
    <text x="704" y="274" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" font-weight="bold" fill="#181818">VP 2</text>
    <!-- Perspective rays -->
    <g stroke="#a3a3a3" stroke-width="0.9">
      <line x1="96" y1="252" x2="400" y2="140"/>
      <line x1="96" y1="252" x2="400" y2="392"/>
      <line x1="704" y1="252" x2="400" y2="140"/>
      <line x1="704" y1="252" x2="400" y2="392"/>
      <line x1="96" y1="252" x2="540" y2="328"/>
      <line x1="704" y1="252" x2="260" y2="328"/>
    </g>
    <!-- Central Box -->
    <polygon points="400,140 264,190 264,330 400,392" fill="#f3f2ee" stroke="#181818" stroke-width="2"/>
    <polygon points="400,140 536,190 536,330 400,392" fill="url(#hatch45)" stroke="#181818" stroke-width="2"/>
    <line x1="400" y1="140" x2="400" y2="392" stroke="#181818" stroke-width="2.2"/>
    <!-- Floating smaller cube above horizon -->
    <polygon points="224,148 182,168 224,186 266,168" fill="#fff" stroke="#181818" stroke-width="1.2"/>
    <polygon points="182,168 182,202 224,218 224,186" fill="#ecebe6" stroke="#181818" stroke-width="1.2"/>
    <polygon points="224,186 224,218 266,202 266,168" fill="url(#hatchCross)" stroke="#181818" stroke-width="1.2"/>
    <text x="400" y="434" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="11" fill="#525252">All receding horizontal edges converge precisely to VP1 or VP2 on the eye-level horizon.</text>'''
    return _wrap("Two-Point Perspective Construction", "Anchor vertical edges at 90° and trace every receding plane back to its vanishing point.", body, badge="FUNDAMENTALS · PERSPECTIVE")


def _plate_line_control() -> str:
    body = '''
    <!-- Section 1: Weighted horizontal strokes -->
    <g transform="translate(56,126)">
      <text x="0" y="0" font-family="ui-sans-serif,sans-serif" font-size="10" letter-spacing="1.5" fill="#525252">A. PARALLEL SHOULDER STROKES</text>
      <line x1="0" y1="22" x2="310" y2="22" stroke="#181818" stroke-width="2.6"/>
      <line x1="0" y1="42" x2="310" y2="42" stroke="#181818" stroke-width="1.6"/>
      <line x1="0" y1="62" x2="310" y2="62" stroke="#181818" stroke-width="1.0"/>
      <line x1="0" y1="82" x2="310" y2="82" stroke="#525252" stroke-width="0.6"/>
      <path d="M0,108 C80,92 140,126 310,104" fill="none" stroke="#181818" stroke-width="2.2"/>
      <path d="M0,136 C100,118 190,152 310,128" fill="none" stroke="#181818" stroke-width="1.1"/>
    </g>
    <!-- Section 2: Ghosted ellipses -->
    <g transform="translate(570,192)">
      <text x="-110" y="-66" font-family="ui-sans-serif,sans-serif" font-size="10" letter-spacing="1.5" fill="#525252">B. GHOSTED ELLIPSES &amp; CONTOURS</text>
      <ellipse cx="0" cy="-22" rx="112" ry="18" fill="none" stroke="#181818" stroke-width="1.2"/>
      <ellipse cx="0" cy="8" rx="112" ry="30" fill="none" stroke="#181818" stroke-width="1.6"/>
      <ellipse cx="0" cy="48" rx="112" ry="44" fill="none" stroke="#525252" stroke-width="0.9" stroke-dasharray="5 3"/>
      <line x1="-120" y1="8" x2="120" y2="8" stroke="#a3a3a3" stroke-width="0.7"/>
      <line x1="0" y1="-48" x2="0" y2="96" stroke="#a3a3a3" stroke-width="0.7"/>
    </g>
    <!-- Section 3: Hatching progression -->
    <g transform="translate(56,318)">
      <text x="0" y="-12" font-family="ui-sans-serif,sans-serif" font-size="10" letter-spacing="1.5" fill="#525252">C. HATCHING &amp; CROSS-HATCHING GRADIENT</text>
      <rect x="0" y="0" width="160" height="94" fill="#fff" stroke="#181818" stroke-width="1"/>
      <rect x="172" y="0" width="160" height="94" fill="url(#hatch45)" stroke="#181818" stroke-width="1"/>
      <rect x="344" y="0" width="160" height="94" fill="url(#hatchCross)" stroke="#181818" stroke-width="1"/>
      <rect x="516" y="0" width="168" height="94" fill="#2a2a2a" stroke="#181818" stroke-width="1"/>
      <path d="M516,0 L684,94 M516,30 L684,60 M550,0 L650,94" stroke="#555" stroke-width="0.8"/>
      <text x="80" y="114" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" fill="#525252">Open Space</text>
      <text x="252" y="114" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" fill="#525252">Single Hatch</text>
      <text x="424" y="114" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" fill="#525252">Cross-Hatch</text>
      <text x="600" y="114" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" fill="#525252">Dense Layered</text>
    </g>'''
    return _wrap("Line Control & Hatching Drills", "Draw confidently from the shoulder; vary line weight to indicate form and proximity.", body, badge="FUNDAMENTALS · LINE")


def _plate_forms() -> str:
    body = '''
    <!-- Cube -->
    <g transform="translate(150,248)">
      <polygon points="0,-78 72,-42 0,-6 -72,-42" fill="#f7f7f5" stroke="#181818" stroke-width="1.6"/>
      <polygon points="-72,-42 0,-6 0,78 -72,42" fill="#dcdad4" stroke="#181818" stroke-width="1.6"/>
      <polygon points="0,-6 72,-42 72,42 0,78" fill="url(#hatchCross)" stroke="#181818" stroke-width="1.6"/>
      <text x="0" y="116" text-anchor="middle" font-family="Georgia,serif" font-size="13" font-weight="bold" fill="#181818">Cube</text>
      <text x="0" y="134" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" fill="#525252">3 flat value planes</text>
    </g>
    <!-- Cylinder -->
    <g transform="translate(340,248)">
      <rect x="-56" y="-58" width="112" height="120" fill="url(#cylGrad)" stroke="#181818" stroke-width="1.5"/>
      <ellipse cx="0" cy="-58" rx="56" ry="20" fill="#f4f3ef" stroke="#181818" stroke-width="1.5"/>
      <ellipse cx="0" cy="62" rx="56" ry="20" fill="url(#cylGrad)" stroke="#181818" stroke-width="1.5"/>
      <text x="0" y="116" text-anchor="middle" font-family="Georgia,serif" font-size="13" font-weight="bold" fill="#181818">Cylinder</text>
      <text x="0" y="134" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" fill="#525252">Curved ellipse + wrap</text>
    </g>
    <!-- Cone -->
    <g transform="translate(520,248)">
      <path d="M0,-82 L60,64 A60,19 0 0,1 -60,64 Z" fill="url(#cylGrad)" stroke="#181818" stroke-width="1.5"/>
      <path d="M-60,64 A60,19 0 0,0 60,64" fill="none" stroke="#181818" stroke-width="1.5"/>
      <text x="0" y="116" text-anchor="middle" font-family="Georgia,serif" font-size="13" font-weight="bold" fill="#181818">Cone</text>
      <text x="0" y="134" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" fill="#525252">Tapering terminator</text>
    </g>
    <!-- Sphere -->
    <g transform="translate(675,252)">
      <circle cx="0" cy="0" r="64" fill="url(#sphereGrad)" stroke="#181818" stroke-width="1.5"/>
      <text x="0" y="112" text-anchor="middle" font-family="Georgia,serif" font-size="13" font-weight="bold" fill="#181818">Sphere</text>
      <text x="0" y="130" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" fill="#525252">Smooth radial falloff</text>
    </g>'''
    return _wrap("The Four Primary 3D Forms", "Every complex subject—portrait, landscape, or architecture—simplifies into these primitives.", body, badge="FUNDAMENTALS · FORM")


def _plate_eye_anatomy() -> str:
    body = '''
    <g transform="translate(220,256)">
      <!-- Socket shadow -->
      <ellipse cx="0" cy="-12" rx="146" ry="96" fill="url(#hatch45)" opacity="0.35"/>
      <!-- Eyeball guide -->
      <circle cx="0" cy="0" r="76" fill="none" stroke="#a3a3a3" stroke-width="1" stroke-dasharray="4 4"/>
      <!-- Upper crease -->
      <path d="M-126,-20 Q-14,-82 118,-26" fill="none" stroke="#181818" stroke-width="1.6"/>
      <!-- Sclera -->
      <path d="M-108,8 Q-12,-58 106,-2 Q-6,52 -108,8 Z" fill="#f9f8f6" stroke="#181818" stroke-width="1.8"/>
      <!-- Upper lid thickness -->
      <path d="M-108,8 Q-12,-60 106,-2 Q-12,-42 -108,8 Z" fill="#1c1c1c"/>
      <!-- Tear duct -->
      <path d="M-108,8 C-118,12 -114,22 -96,15" fill="#d9d7d2" stroke="#181818" stroke-width="1"/>
      <!-- Iris & pupil -->
      <circle cx="0" cy="-2" r="38" fill="#4f4f4f" stroke="#141414" stroke-width="2"/>
      <circle cx="0" cy="-2" r="33" fill="url(#hatchCross)"/>
      <circle cx="0" cy="-2" r="15" fill="#0d0d0d"/>
      <!-- Catchlight -->
      <rect x="-18" y="-22" width="13" height="10" rx="2" fill="#ffffff"/>
      <circle cx="14" cy="14" r="3" fill="#ffffff" opacity="0.75"/>
      <!-- Lower lid shelf -->
      <path d="M-92,16 Q-6,52 94,10" fill="none" stroke="#525252" stroke-width="1"/>
      <!-- Brow -->
      <path d="M-136,-76 Q-22,-112 132,-68" fill="none" stroke="#181818" stroke-width="4" stroke-linecap="round"/>
      <!-- Callout lines -->
    </g>
    <g font-family="ui-sans-serif,sans-serif" font-size="11" fill="#181818">
      <line x1="220" y1="222" x2="450" y2="152" stroke="#525252" stroke-width="0.9"/>
      <circle cx="220" cy="222" r="3" fill="#181818"/>
      <text x="460" y="156" font-weight="bold">Upper Lid Plane &amp; Lash Shadow</text>
      <text x="460" y="170" fill="#525252" font-size="10">Casts a soft shadow across top third of iris</text>

      <line x1="204" y1="234" x2="450" y2="214" stroke="#525252" stroke-width="0.9"/>
      <circle cx="204" cy="234" r="3" fill="#181818"/>
      <text x="460" y="218" font-weight="bold">Sharp Catchlight</text>
      <text x="460" y="232" fill="#525252" font-size="10">Preserve crisp paper white for life &amp; moisture</text>

      <line x1="220" y1="292" x2="450" y2="282" stroke="#525252" stroke-width="0.9"/>
      <circle cx="220" cy="292" r="3" fill="#181818"/>
      <text x="460" y="286" font-weight="bold">Lower Eyelid Thickness</text>
      <text x="460" y="300" fill="#525252" font-size="10">Catches light before wrapping into shadow</text>

      <line x1="114" y1="268" x2="450" y2="348" stroke="#525252" stroke-width="0.9"/>
      <circle cx="114" cy="268" r="3" fill="#181818"/>
      <text x="460" y="352" font-weight="bold">Lacrimal Caruncle (Tear Duct)</text>
      <text x="460" y="366" fill="#525252" font-size="10">Recesses inside the inner corner plane</text>
    </g>'''
    return _wrap("Eye Construction & Anatomy", "Wrap the eyelids over the spherical eyeball; shade the sclera softly so it turns in space.", body, badge="PORTRAIT · FEATURES")


def _plate_composition() -> str:
    body = '''
    <rect x="110" y="130" width="580" height="310" fill="#f9f8f6" stroke="#181818" stroke-width="1.6"/>
    <!-- Rule of thirds grid -->
    <line x1="303" y1="130" x2="303" y2="440" stroke="#181818" stroke-width="1" stroke-dasharray="6 4"/>
    <line x1="497" y1="130" x2="497" y2="440" stroke="#181818" stroke-width="1" stroke-dasharray="6 4"/>
    <line x1="110" y1="233" x2="690" y2="233" stroke="#181818" stroke-width="1" stroke-dasharray="6 4"/>
    <line x1="110" y1="337" x2="690" y2="337" stroke="#181818" stroke-width="1" stroke-dasharray="6 4"/>
    <!-- Stylized focal landscape -->
    <path d="M110,337 Q260,305 400,322 T690,337 L690,440 L110,440 Z" fill="url(#hatch45)" opacity="0.5"/>
    <polygon points="110,337 220,256 303,310 385,264 497,337" fill="#d9d7d2" opacity="0.8"/>
    <rect x="285" y="182" width="36" height="155" fill="#1d1d1d"/>
    <circle cx="303" cy="233" r="14" fill="none" stroke="#181818" stroke-width="2"/>
    <circle cx="497" cy="233" r="6" fill="#181818"/>
    <circle cx="303" cy="337" r="6" fill="#181818"/>
    <circle cx="497" cy="337" r="6" fill="#181818"/>
    <!-- Golden curve overlay -->
    <path d="M110,440 Q200,145 497,233 T690,142" fill="none" stroke="#181818" stroke-width="1.3" opacity="0.65"/>
    <text x="326" y="224" font-family="ui-sans-serif,sans-serif" font-size="11" font-weight="bold" fill="#181818">PRIMARY FOCAL POINT</text>
    <text x="118" y="328" font-family="ui-sans-serif,sans-serif" font-size="10" fill="#525252">LOW HORIZON = OPEN SKY</text>'''
    return _wrap("Composition & Rule of Thirds", "Place focal elements on intersections and guide the viewer's eye with leading lines.", body, badge="FUNDAMENTALS · COMPOSITION")


def _plate_gesture() -> str:
    body = '''
    <!-- Pose 1 -->
    <g transform="translate(175,268)">
      <path d="M-8,-118 C18,-80 -22,20 12,118" fill="none" stroke="#a3a3a3" stroke-width="2" stroke-dasharray="5 3"/>
      <ellipse cx="0" cy="-108" rx="16" ry="22" fill="none" stroke="#181818" stroke-width="1.8"/>
      <path d="M-24,-66 L26,-56" stroke="#181818" stroke-width="2.2"/>
      <path d="M-18,16 L22,24" stroke="#181818" stroke-width="2.2"/>
      <path d="M-24,-66 C-52,-40 -42,8 -28,22 M26,-56 C56,-34 62,-8 44,12" fill="none" stroke="#181818" stroke-width="1.7"/>
      <path d="M-12,18 C-16,66 -32,102 -36,130 M16,22 C28,66 36,96 26,130" fill="none" stroke="#181818" stroke-width="1.7"/>
      <text x="0" y="160" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="bold">Line of Action</text>
    </g>
    <!-- Pose 2: Mass boxes -->
    <g transform="translate(405,268)">
      <ellipse cx="0" cy="-108" rx="17" ry="23" fill="#f3f2ee" stroke="#181818" stroke-width="1.6"/>
      <polygon points="-24,-68 28,-58 18,-10 -20,-18" fill="url(#hatch45)" stroke="#181818" stroke-width="1.6"/>
      <polygon points="-20,12 24,20 20,46 -18,38" fill="#e5e5e5" stroke="#181818" stroke-width="1.6"/>
      <line x1="-22" y1="-68" x2="-40" y2="18" stroke="#181818" stroke-width="2"/>
      <line x1="26" y1="-58" x2="54" y2="-4" stroke="#181818" stroke-width="2"/>
      <line x1="-12" y1="42" x2="-28" y2="128" stroke="#181818" stroke-width="2.2"/>
      <line x1="14" y1="46" x2="34" y2="126" stroke="#181818" stroke-width="2.2"/>
      <text x="0" y="160" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="bold">Ribcage &amp; Pelvis Tilt</text>
    </g>
    <!-- Pose 3: Anatomical silhouette -->
    <g transform="translate(630,268)">
      <path d="M-2,-130 C16,-130 22,-100 10,-86 L34,-66 C48,-46 58,-18 46,16 C38,4 30,-20 22,-32 C16,-6 24,18 28,44 C36,80 34,108 26,134 L12,134 C12,102 8,70 -2,48 C-14,72 -24,104 -28,134 L-44,134 C-42,102 -30,68 -24,38 C-28,10 -22,-16 -24,-34 C-34,-20 -38,6 -42,24 L-54,18 C-56,-22 -44,-54 -22,-70 L-8,-86 C-18,-102 -16,-130 -2,-130 Z" fill="#232323" opacity="0.88"/>
      <text x="0" y="160" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="bold">Rhythm &amp; Silhouette</text>
    </g>'''
    return _wrap("Gesture Drawing & Contrapposto", "Capture energy with a single flowing S-curve before constructing ribcage and pelvic masses.", body, badge="ANATOMY · GESTURE")


def _plate_color_theory() -> str:
    # Monochrome academy representation showing luminance weight + hue labels
    labels = ["Yellow", "Y-Orange", "Orange", "R-Orange", "Red", "R-Violet", "Violet", "B-Violet", "Blue", "B-Green", "Green", "Y-Green"]
    gray_vals = [235, 210, 185, 155, 128, 92, 68, 86, 108, 138, 170, 206]
    import math
    segs = []
    cx, cy, r_out, r_in = 250, 268, 128, 62
    for i in range(12):
        a0 = math.radians(i * 30 - 105)
        a1 = math.radians((i + 1) * 30 - 105)
        x0, y0 = cx + r_out * math.cos(a0), cy + r_out * math.sin(a0)
        x1, y1 = cx + r_out * math.cos(a1), cy + r_out * math.sin(a1)
        x2, y2 = cx + r_in * math.cos(a1), cy + r_in * math.sin(a1)
        x3, y3 = cx + r_in * math.cos(a0), cy + r_in * math.sin(a0)
        g = gray_vals[i]
        segs.append(f'<path d="M{x0:.1f},{y0:.1f} A{r_out},{r_out} 0 0,1 {x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f} A{r_in},{r_in} 0 0,0 {x3:.1f},{y3:.1f} Z" fill="rgb({g},{g},{g})" stroke="#181818" stroke-width="1"/>')
        am = (a0 + a1) / 2
        lx, ly = cx + (r_out + 24) * math.cos(am), cy + (r_out + 24) * math.sin(am)
        segs.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" dominant-baseline="middle" font-family="ui-sans-serif,sans-serif" font-size="9" fill="#404040">{labels[i]}</text>')
    body = "".join(segs) + '''
    <line x1="250" y1="140" x2="250" y2="396" stroke="#181818" stroke-width="1.3" stroke-dasharray="4 3"/>
    <text x="250" y="272" text-anchor="middle" font-family="Georgia,serif" font-size="11" fill="#181818">VALUE</text>
    <!-- Harmony Cards -->
    <g transform="translate(465,148)" font-family="ui-sans-serif,sans-serif">
      <text x="0" y="0" font-size="10" letter-spacing="1.5" fill="#525252">CORE HARMONIES (BY VALUE)</text>
      <text x="0" y="34" font-size="12" font-weight="bold" fill="#181818">Complementary</text>
      <text x="0" y="50" font-size="10" fill="#525252">Opposite hues create peak chromatic contrast.</text>
      <rect x="0" y="60" width="90" height="18" fill="#d4d4d4" stroke="#181818"/><rect x="98" y="60" width="90" height="18" fill="#404040" stroke="#181818"/>

      <text x="0" y="106" font-size="12" font-weight="bold" fill="#181818">Analogous</text>
      <text x="0" y="122" font-size="10" fill="#525252">Adjacent hues build serene unity &amp; mood.</text>
      <rect x="0" y="132" width="60" height="18" fill="#e5e5e5" stroke="#181818"/><rect x="64" y="132" width="60" height="18" fill="#bdbdbd" stroke="#181818"/><rect x="128" y="132" width="60" height="18" fill="#8c8c8c" stroke="#181818"/>

      <text x="0" y="178" font-size="12" font-weight="bold" fill="#181818">Value Before Chroma</text>
      <text x="0" y="194" font-size="10" fill="#525252">If values read clearly in grayscale, color sings.</text>
      <rect x="0" y="204" width="240" height="18" fill="url(#washGrad)" stroke="#181818"/>
    </g>'''
    return _wrap("Colour Wheel & Value Relationships", "Relative luminance determines form; hue and temperature convey light and atmosphere.", body, badge="FUNDAMENTALS · COLOUR")


def _plate_wash_medium() -> str:
    body = '''
    <rect x="74" y="128" width="204" height="270" fill="url(#washGrad)" stroke="#181818" stroke-width="1.2"/>
    <text x="176" y="420" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="bold">Graded Wash</text>
    <rect x="298" y="128" width="204" height="270" fill="#f7f6f2" stroke="#181818" stroke-width="1.2"/>
    <ellipse cx="380" cy="240" rx="68" ry="52" fill="#2b2b2b" opacity="0.22" filter="url(#softBlur)"/>
    <ellipse cx="425" cy="296" rx="56" ry="44" fill="#181818" opacity="0.34" filter="url(#softBlur)"/>
    <ellipse cx="352" cy="298" rx="44" ry="34" fill="#525252" opacity="0.28" filter="url(#softBlur)"/>
    <text x="400" y="420" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="bold">Wet-on-Wet Blooms</text>
    <rect x="522" y="128" width="204" height="270" fill="#f7f6f2" stroke="#181818" stroke-width="1.2"/>
    <path d="M542,350 Q624,180 704,350 Z" fill="#1f1f1f" opacity="0.25"/>
    <path d="M558,350 Q624,220 692,350 Z" fill="#1f1f1f" opacity="0.45"/>
    <path d="M582,350 Q624,268 666,350 Z" fill="#141414" opacity="0.72"/>
    <text x="624" y="420" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="bold">Layered Glazing</text>'''
    return _wrap("Wash Control & Transparent Layering", "Master water-to-pigment ratios: graded washes, soft wet merges, and crisp dry glazes.", body, badge="PAINTING · WATER MEDIA")


def _plate_mandala() -> str:
    import math
    rings = []
    cx, cy = 400, 272
    for r in [28, 60, 96, 132, 152]:
        rings.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#181818" stroke-width="1"/>')
    for i in range(16):
        ang = math.radians(i * 22.5)
        x1, y1 = cx + 60 * math.cos(ang), cy + 60 * math.sin(ang)
        x2, y2 = cx + 132 * math.cos(ang), cy + 132 * math.sin(ang)
        rings.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#737373" stroke-width="0.7"/>')
        ang_l = math.radians(i * 22.5 - 8)
        ang_r = math.radians(i * 22.5 + 8)
        xm, ym = cx + 96 * math.cos(ang), cy + 96 * math.sin(ang)
        xl, yl = cx + 62 * math.cos(ang_l), cy + 62 * math.sin(ang_l)
        xr, yr = cx + 62 * math.cos(ang_r), cy + 62 * math.sin(ang_r)
        rings.append(f'<path d="M{xl:.1f},{yl:.1f} Q{xm:.1f},{ym:.1f} {xr:.1f},{yr:.1f}" fill="none" stroke="#181818" stroke-width="1.3"/>')
        p_tip_x, p_tip_y = cx + 146 * math.cos(ang), cy + 146 * math.sin(ang)
        p_l_x, p_l_y = cx + 104 * math.cos(math.radians(i * 22.5 - 10)), cy + 104 * math.sin(math.radians(i * 22.5 - 10))
        p_r_x, p_r_y = cx + 104 * math.cos(math.radians(i * 22.5 + 10)), cy + 104 * math.sin(math.radians(i * 22.5 + 10))
        rings.append(f'<path d="M{p_l_x:.1f},{p_l_y:.1f} Q{p_tip_x:.1f},{p_tip_y:.1f} {p_r_x:.1f},{p_r_y:.1f}" fill="none" stroke="#181818" stroke-width="1.1"/>')
        dx, dy = cx + 44 * math.cos(ang), cy + 44 * math.sin(ang)
        rings.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="3" fill="#181818"/>')
    body = "".join(rings)
    return _wrap("Radial Symmetry & Traditional Pattern", "Build concentric compass rings and divide by equal degrees before repeating motifs.", body, badge="TRADITIONAL & DECORATIVE")


def _plate_digital_layers() -> str:
    body = '''
    <!-- Isometric layer stack -->
    <g transform="translate(260,260)">
      <polygon points="-140,86 0,136 140,86 0,36" fill="#232323" stroke="#181818" stroke-width="1.5"/>
      <text x="166" y="92" font-family="ui-sans-serif,sans-serif" font-size="11" font-weight="bold">Layer 1 · Value Underpainting</text>

      <polygon points="-140,36 0,86 140,36 0,-14" fill="#a8a8a8" opacity="0.88" stroke="#181818" stroke-width="1.5"/>
      <text x="166" y="42" font-family="ui-sans-serif,sans-serif" font-size="11" font-weight="bold">Layer 2 · Local Colours / Midtones</text>

      <polygon points="-140,-14 0,36 140,-14 0,-64" fill="#dcdad4" opacity="0.88" stroke="#181818" stroke-width="1.5"/>
      <path d="M-64,-12 Q0,-46 58,-12 Q0,18 -64,-12 Z" fill="url(#hatch45)" stroke="#181818" stroke-width="0.9"/>
      <text x="166" y="-8" font-family="ui-sans-serif,sans-serif" font-size="11" font-weight="bold">Layer 3 · Lighting &amp; Shadows (Multiply)</text>

      <polygon points="-140,-64 0,-14 140,-64 0,-114" fill="#ffffff" opacity="0.92" stroke="#181818" stroke-width="1.5"/>
      <circle cx="-10" cy="-64" r="14" fill="#181818"/>
      <text x="166" y="-58" font-family="ui-sans-serif,sans-serif" font-size="11" font-weight="bold">Layer 4 · Linework &amp; Rim Highlights</text>
    </g>'''
    return _wrap("Digital Painting Layer Architecture", "Separate structure, values, colour, lighting, and polish for non-destructive control.", body, badge="DIGITAL ART · WORKFLOW")


def _plate_sculpture() -> str:
    body = '''
    <g transform="translate(260,278)">
      <ellipse cx="0" cy="112" rx="116" ry="20" fill="#222" opacity="0.18" filter="url(#softBlur)"/>
      <rect x="-78" y="88" width="156" height="28" fill="#1f1f1f"/>
      <path d="M-24,88 C-28,50 -58,32 -52,-20 C-48,-66 -18,-128 0,-144 C18,-128 48,-66 52,-20 C58,32 28,50 24,88 Z" fill="url(#cylGrad)" stroke="#181818" stroke-width="1.5"/>
      <path d="M-38,-22 Q0,-4 42,-22 M-42,22 Q0,40 44,22 M-22,-92 Q0,-78 24,-92" fill="none" stroke="#181818" stroke-width="0.9" stroke-dasharray="4 3"/>
    </g>
    <g transform="translate(465,165)" font-family="ui-sans-serif,sans-serif">
      <text x="0" y="0" font-size="10" letter-spacing="1.5" fill="#525252">THREE-DIMENSIONAL DESIGN</text>
      <text x="0" y="34" font-size="14" font-weight="bold" fill="#181818">Read Every 360° Silhouette</text>
      <text x="0" y="54" font-size="11" fill="#525252">Rotate the piece every 15 minutes to keep</text>
      <text x="0" y="70" font-size="11" fill="#525252">primary masses balanced from all angles.</text>
      <text x="0" y="114" font-size="14" font-weight="bold" fill="#181818">Armature → Mass → Planes → Surface</text>
      <text x="0" y="134" font-size="11" fill="#525252">Never detail before structural balance is locked.</text>
    </g>'''
    return _wrap("Sculptural Mass & Contour Lines", "Carve or model broad primary forms before introducing surface texture and tool marks.", body, badge="3D & SCULPTURE DISCIPLINE")


def _plate_generic(title: str, subtitle: str, badge: str) -> str:
    body = '''
    <g transform="translate(86,144)">
      <rect x="0" y="0" width="286" height="252" fill="#fff" stroke="#181818" stroke-width="1.3"/>
      <line x1="0" y1="126" x2="286" y2="126" stroke="#e5e5e5" stroke-width="1"/>
      <line x1="143" y1="0" x2="143" y2="252" stroke="#e5e5e5" stroke-width="1"/>
      <circle cx="143" cy="126" r="78" fill="url(#sphereGrad)" stroke="#181818" stroke-width="1.2"/>
      <path d="M52,188 L112,96 L186,148 L242,68" fill="none" stroke="#181818" stroke-width="1.6"/>
      <text x="143" y="238" text-anchor="middle" font-family="ui-sans-serif,sans-serif" font-size="10" letter-spacing="1.5" fill="#525252">OBSERVATION · FORM · VALUE</text>
    </g>
    <g transform="translate(418,162)" font-family="ui-sans-serif,sans-serif">
      <text x="0" y="0" font-size="10" letter-spacing="1.5" fill="#525252">ACADEMY STUDY PROTOCOL</text>
      <text x="0" y="34" font-size="13" font-weight="bold" fill="#181818">01. Tool Calibration &amp; Posture</text>
      <text x="0" y="52" font-size="11" fill="#525252">Test mark-making range on scrap stock first.</text>
      <text x="0" y="88" font-size="13" font-weight="bold" fill="#181818">02. Big Shapes &amp; Proportions</text>
      <text x="0" y="106" font-size="11" fill="#525252">Measure negative spaces before adding detail.</text>
      <text x="0" y="142" font-size="13" font-weight="bold" fill="#181818">03. Value Grouping &amp; Edge Control</text>
      <text x="0" y="160" font-size="11" fill="#525252">Separate light family clearly from shadow family.</text>
      <text x="0" y="196" font-size="13" font-weight="bold" fill="#181818">04. Critique &amp; Revision</text>
      <text x="0" y="214" font-size="11" fill="#525252">Step back 6 feet or flip view to verify balance.</text>
    </g>'''
    return _wrap(title, subtitle, body, badge=badge)


def render_plate(plate_key: str) -> str:
    key = (plate_key or "graphite_basics").lower().strip()
    mapping = {
        "shading_sphere": _plate_shading_sphere,
        "value_scale": _plate_shading_sphere,
        "loomis_head": _plate_loomis_head,
        "portrait_proportions": _plate_loomis_head,
        "perspective_grid": _plate_perspective,
        "line_control": _plate_line_control,
        "graphite_basics": _plate_line_control,
        "forms_3d": _plate_forms,
        "eye_anatomy": _plate_eye_anatomy,
        "composition_thirds": _plate_composition,
        "gesture_figure": _plate_gesture,
        "color_wheel": _plate_color_theory,
        "watercolor_wash": _plate_wash_medium,
        "mandala_grid": _plate_mandala,
        "digital_layers": _plate_digital_layers,
        "sculpture_form": _plate_sculpture,
    }
    if key in mapping:
        return mapping[key]()
    pretty = key.replace("_", " ").title()
    return _plate_generic(
        pretty,
        "Structured studio plate illustrating foundational relationships for this discipline.",
        "ARTVERSE PLATE",
    )
