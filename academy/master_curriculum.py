"""
Conservatory-grade deep curriculum generator for ARTVERSE.
Produces genuine, discipline-specific technical depth (theory/physics/anatomy,
exact specs & ratios, multi-pass pro workflows, root-cause diagnostics, timed
mastery drills, and weighted critique rubrics) scaled by Course Level (1..7)
and Step Phase (1..5), while keeping the simple Tamil intuition clear.
"""


DISCIPLINE_PACKS = {
    "graphite": {
        "label": "Graphite Drawing (Atelier Dry-Media Science)",
        "theory": (
            "Graphite marks are micro-platelets of crystalline carbon sheared onto paper tooth peaks. "
            "Hard leads (2H–6H) contain higher kaolin clay ratios (~50–65%) that burnish tooth gently for light, crisp construction, "
            "while soft leads (4B–8B) deposit dense low-clay graphite capable of ~10–14% light reflectance—except where heavy pressure causes "
            "metallic specular 'graphite shine'. Professional control relies on layering multiple light passes at changing stroke angles "
            "(0°, 30°, 60°) rather than crushing fibers in one dark pass."
        ),
        "specs": [
            ("Block-in Grade", "2H or HB long-point (~18mm exposed wood), pressure < 15g"),
            ("Midtone Layering", "HB → 2B side-shading at 25° barrel angle to paper"),
            ("Core & Occlusion Darks", "4B → 6B → 8B matte carbon-graphite (eliminates glare)"),
            ("Paper Specification", "150–250gsm acid-free cotton/alpha-cellulose; Vellum tooth for realism, Bristol smooth for hyperrealism"),
            ("Value Scale Target", "9 distinct steps from Value 1 (raw paper white, ~92% reflectance) to Value 9 (8B matte black, ~6%)"),
            ("Lighting Ratio", "Single diffused 45° key light above & left/right to separate light & shadow families cleanly"),
        ],
        "formulas": [
            "Value Compression Rule: Light family = Values 1–4 · Shadow family = Values 6–9 · Never let reflected light exceed Value 5.",
            "Edge Hierarchy: Focal center = Hard/Firm edges · Turning curvature = Soft gradated edges · Background recede = Lost edges.",
            "Hatching Angle Rule: Avoid 90° tic-tac-toe grids; layer parallel hatches at 20°–35° acute intersections.",
        ],
        "workflow": [
            ("Pass 1 — Envelope & Plumb Lines", "Use 2H overhand grip. Establish outer bounding polygon, tilt angles, and vertical/horizontal plumb anchors."),
            ("Pass 2 — Sub-Shapes & Negative Space", "Map inner major planes and verify silhouette by checking empty air shapes around the subject."),
            ("Pass 3 — Terminator & Shadow Mapping", "Plot the exact line where light stops hitting the form; trace cast shadows projected along key-light rays."),
            ("Pass 4 — Unified Shadow Wash", "Fill the entire shadow family evenly at Value 6 using 2B side-stroke; keep highlights strictly untouched."),
            ("Pass 5 — Value Modulation & Core", "Deepen the core shadow band along the terminator and razor-sharp occlusion contacts using 4B–6B."),
            ("Pass 6 — Halftone Turning & Blending", "Bridge terminator into lit midtones using HB–H hatching feathered lightly with a dry chamois or #2 stump."),
            ("Pass 7 — Micro-Texture & Edge Polish", "Lift crisp speculars with sliced vinyl/Mono-Zero eraser; soften secondary contours; sign & apply light workable fixative."),
        ],
        "diagnostics": [
            ("Muddy flat shading", "Over-blending everything with fingers/stump; no value separation", "Strip back with kneaded lift; rebuild dark family at Value 6–8 leaving Value 1–3 crisp."),
            ("Shiny metallic darks", "Single heavy pressure pass crushed paper fibers with 6B graphite", "Switch to multi-pass buildup or matte carbon pencil (Staedtler Lumograph Black / Mars Matte)."),
            ("Scratchy 'hairy' outlines", "Drawing from wrist/fingers with short overlapping flicks", "Lock wrist, pivot from shoulder/elbow, ghost each stroke 2× before touching paper."),
            ("Proportions drift right/down", "Drawing too close & forgetting comparative sighting", "Hold pencil straight at locked arm length; measure head-units and flip artwork horizontally every 15 min."),
        ],
        "drills": [
            ("Novice", "Draw 5 seamless 9-step value bars (1.5 × 9 cm each) — 20 min, zero stump blending allowed."),
            ("Intermediate", "Cast/Sphere 3-hour sight-size study maintaining crisp Value 1–9 separation and zero contour outlines."),
            ("Mastery", "6-hour hyper-controlled texture grid: matte plaster, brushed metal, woven linen, crumpled paper, glass sphere."),
        ],
        "rubric": [("Structural & Sighting Accuracy", 25), ("Value Family Separation (1–9)", 30), ("Edge Variety (Hard/Firm/Soft/Lost)", 20), ("Surface Craft & Zero Shine", 15), ("Observation & Cleanliness", 10)],
    },
    "charcoal": {
        "label": "Charcoal & Subtractive Chiaroscuro",
        "theory": (
            "Unlike reflective graphite, charcoal absorbs light almost completely (~3–5% reflectance in compressed form), creating velvety "
            "museum-grade chiaroscuro. Willow/vine charcoal sits lightly on tooth for fast atmospheric gesture and lifting, while compressed "
            "charcoal binds tightly with gum/clay for permanent structural blacks. Master atelier technique uses a subtractive mid-value ground: "
            "tone the sheet evenly at Value 5, lift lights with kneaded eraser, and push darks with compressed sticks."
        ),
        "specs": [
            ("Ground Tone", "Medium willow charcoal rubbed evenly with chamois to Value 5"),
            ("Core Darks", "Soft compressed charcoal pencil (General's 6B / Nitram H/HB/B)"),
            ("Eraser Carving", "Kneaded eraser rolled to point (soft lifts) + vinyl wedge (sharp highlights)"),
            ("Paper Stock", "160–300gsm textured laid charcoal paper (Ingres / Canson Mi-Teintes / Strahmore 500)"),
            ("Working Distance", "Easel at vertical 85° angle, arm's length standing posture"),
            ("Archival Finish", "3 ultra-light mist coats workable fixative at 35cm distance + glassine interleave"),
        ],
        "formulas": [
            "Mass-First Equation: 1 Shadow Shape (Value 7) + 1 Light Shape (Value 3) before ANY detail exists.",
            "Subtractive Lift Ratio: Reserve 85% of sheet in mid-values; spend pure white/black only on the top 15% focal zone.",
            "Chiaroscuro Contrast Ratio: Target at least 6:1 value contrast between key-lit plane and adjacent background.",
        ],
        "workflow": [
            ("Pass 1 — Toned Ground", "Dust sheet with crushed willow powder, buff smooth into uniform Value 5 atmospheric veil."),
            ("Pass 2 — Gestural Block-In", "Sweep dominant axes, angle tilts, and outer envelope with side of thin willow stick."),
            ("Pass 3 — Big Light Wipeout", "Carve primary light shapes cleanly using rolled kneaded eraser or folded chamois corner."),
            ("Pass 4 — Shadow Consolidation", "Push entire shadow mass down to Value 7–8 with broad flat charcoal strokes."),
            ("Pass 5 — Planar Turn & Halftones", "Bridge light and shadow planes with soft feathering; keep reflected light muted at Value 6."),
            ("Pass 6 — Sharp Focal Accents", "Drop compressed charcoal into occlusion creases & razor highlight ticks with precision vinyl."),
            ("Pass 7 — Atmospheric Polish", "Soften peripheral silhouettes with large synthetic dry brush so focal area snaps forward."),
        ],
        "diagnostics": [
            ("Chalky muddy highlights", "Trying to erase directly over thick compressed charcoal", "Keep early passes strictly willow/vine; save compressed charcoal ONLY for final shadow locks."),
            ("Paper tooth destroyed", "Aggressive scrubbing with hard rubber eraser", "Dab-lift gently with kneaded putty rather than dragging sideways."),
            ("Lost dramatic depth", "Reflected light drawn too bright (looks like second light source)", "Knock bounce light back down 2 full values so shadow family reads unified."),
            ("Unintended fingerprint smears", "Hand resting on charcoal surface", "Use a mahlstick or clean glassine bridge sheet beneath drawing hand."),
        ],
        "drills": [
            ("Novice", "20 × 2-minute subtractive silhouette studies on Value 5 toned paper."),
            ("Intermediate", "Single-light plaster cube + draped linen cloth (2 hours) emphasizing hard vs soft cast shadow edges."),
            ("Mastery", "Dramatic Rembrandt-lit portrait/still-life (8 hours) using 100% cotton laid sheet."),
        ],
        "rubric": [("Big Shape Silhouette Readability", 25), ("Shadow Family Unity", 25), ("Subtractive Highlight Restraint", 20), ("Edge Orchestration", 20), ("Surface Preservation", 10)],
    },
    "portrait": {
        "label": "Portrait Master Academy (Loomis & Facial Anatomy)",
        "theory": (
            "The human head is an asymmetric egg-sphere built over the cranium, zygomatic cheekbones, maxilla barrel, and hinged mandible jaw. "
            "Likeness is governed FIRST by skull proportions, cranial tilt (pitch, yaw, roll), and shadow-shape geometry—NEVER by isolated eye/lip "
            "rendering. The Loomis method encodes exact anatomical thirds while allowing free rotation in 3D perspective. Understanding subcutaneous "
            "fat pads, orbicularis oculi/oris muscles, and dermal subsurface scattering separates lifeless masks from living portraiture."
        ),
        "specs": [
            ("Vertical Thirds (Equal)", "Hairline → Brow (1/3) · Brow → Nose Base (1/3) · Nose Base → Chin (1/3)"),
            ("Horizontal Width", "Total face width ≈ 5 eye-widths; inner eye spacing = exactly 1 eye-width"),
            ("Mouth Landmark", "Mouth corners align vertically below inner iris/medial third; lip parting = 1/3 down from nose to chin"),
            ("Ear Placement", "Top of helix aligns with Brow line; bottom of lobe aligns with Nose Base (on level head)"),
            ("Loomis Temple Slice", "Cut ~1/6 off left & right cranial sphere; oval represents flat temporal plane"),
            ("Jawline Angle", "Mandible drops below ear hinge, angles inward smoothly toward chin plane depending on age/sex"),
        ],
        "formulas": [
            "3/4 Rotation Rule: Centerline bends around sphere curvature; far eye compresses horizontally ~25–35% via foreshortening.",
            "Eyeball Physics: Eyelids wrap over a ~24mm sphere—upper lid casts shadow across top 20–30% of iris; lower lid catches upward key light.",
            "Skin Value Zones: Forehead (warmer/lighter) · Eye/Nose mid-face (higher chromatic warmth/blood flow) · Jaw/Chin (cooler/slightly darker).",
        ],
        "workflow": [
            ("Pass 1 — Cranial Sphere & Axis", "Construct tilted ball; locate vertical centerline wrapping forward surface + brow equator line."),
            ("Pass 2 — Side Planes & Jaw Block", "Flatten temporal ovals, project thirds downward, attach mandible wedge + neck cylinder angled forward ~12°."),
            ("Pass 3 — Feature Socket Architecture", "Carve eye-socket keystone planes, nasal pyramid box, cylindrical mouth barrel BEFORE drawing features."),
            ("Pass 4 — Shadow Pattern Lock", "Map light vs shadow terminator across brow, cheek zygoma, nose base, upper lip, chin & neck cast shadow."),
            ("Pass 5 — Feature Modeling", "Wrap eyelids, nasal wings, Cupid's bow, and ear concha into existing shadow mass—avoid stark white sclera."),
            ("Pass 6 — Hair Masses & Flow", "Group hair into 3–5 broad ribbons following skull volume; place dark roots & soft sheen highlight bands."),
            ("Pass 7 — Likeness & Dermal Texture", "Check negative shapes + mirror flip; refine micro-pores, stray lashes, and sharp focal iris catchlight."),
        ],
        "diagnostics": [
            ("Eyes placed too high (cartoon look)", "Measuring head height from forehead instead of full cranium top", "True eye line sits halfway between skull crown and chin tip (50% mark)."),
            ("Flat sticker-like features", "Drawing eye/lip outlines on a flat plane instead of wrapped cylinders/spheres", "Shade the eyeball sclera gently at outer corners and darken philtrum/lower lip overhang."),
            ("Stiff disconnected neck/shoulders", "Drawing neck straight vertical like a tube", "Angle sternocleidomastoid muscles forward from mastoid behind ear to clavicle pit."),
            ("Creepy over-outlined teeth/lashes", "Drawing every single tooth edge and radial lash spike", "Unify teeth into one curved cylinder shadow; clump lashes into tapered wedge ribbons."),
        ],
        "drills": [
            ("Novice", "20 rapid Loomis head armatures (front, 3/4, profile, tilted up/down) — 3 min each."),
            ("Intermediate", "4 focused 90-min planar studies: Eye socket, Nose pyramid, Lip barrel, Ear helix from life/casts."),
            ("Mastery", "12-hour finished studio portrait (graphite/charcoal/oil) capturing unmistakable likeness, skin luminance & mood."),
        ],
        "rubric": [("Cranial Construction & Tilt", 25), ("Feature Proportions & Likeness", 25), ("Unified Shadow Planes", 20), ("Edge Softness (Skin vs Focal)", 15), ("Hair Volume & Neck Integration", 15)],
    },
    "watercolor": {
        "label": "Watercolor Science & Transparent Glazing",
        "theory": (
            "Transparent watercolor has no white pigment: luminosity comes from daylight passing through suspended mineral/organic pigment particles, "
            "bouncing off white 100% cotton sizing, and returning to the viewer's eye. Control hinges entirely on matching TWO moisture clocks: "
            "**paper wetness** (bone dry, satin sheen, glistening puddle) and **brush pigment load** (tea, milk, cream, butter). "
            "Fighting drying paper causes blooms/cauliflowers; working with moisture timing creates effortless luminous atmosphere."
        ),
        "specs": [
            ("Paper Standard", "300gsm (140lb) 100% cotton cold-press (Arches / Saunders Waterford / Fabriano Artistico)"),
            ("Board Tilt Angle", "15°–20° inclined easel for seamless gravity-fed graded washes"),
            ("Consistency Scale", "Tea (10:1 water:paint sky wash) · Milk (3:1 midtone) · Cream (1:1 rich shadows) · Butter (drybrush darks)"),
            ("Brush Kit", "Squirrel/synthetic quill mop #10–12 (washes) + Kolinsky round #6/#8 (detail) + Flat #12 (lifting) + Rigger #1"),
            ("Pigment Properties", "Check tube codes: Transparent (□), Semi-transparent (◩), Granulating (G), Staining (St)"),
            ("Palette Triad (Split Primary)", "Warm/Cool Yellow, Red, Blue (e.g. Hansa/New Gamboge, Pyrrol/Quinacridone Rose, Ultramarine/Phthalo Blue)"),
        ],
        "formulas": [
            "Bloom Prevention Law: Never touch a drying matte-damp wash with a wetter brush—wait for 100% dry or match wetness exactly.",
            "Light-to-Dark Layering: Save Value 1–2 white paper FIRST via negative painting or masking fluid; glaze progressively darker.",
            "Atmospheric Perspective: Distant mountains = cooler hue + lighter value + soft wet-on-wet edges; foreground = warmer + darker + dry crisp edges.",
        ],
        "workflow": [
            ("Pass 1 — Stretch & Underdrawing", "Tape 300gsm cotton sheet securely on 4 edges; sketch light minimal HB guide (avoid heavy erasing that breaks sizing)."),
            ("Pass 2 — Paper-Wet Value 1–2 Wash", "Flood sky/light zones cleanly with clear water; drop tea-consistency warm-to-cool graded washes using bead control."),
            ("Pass 3 — Wet-on-Wet Midground", "At 'satin sheen' stage (no standing puddles), charge milk-consistency hills/foliage allowing organic soft merges."),
            ("Pass 4 — Full Dry Pause (Critical!)", "Wait until paper feels room-temperature (not cool to back of hand) before adding sharp contours."),
            ("Pass 5 — Layered Glazing & Shadows", "Apply transparent shadow glazes (Ultramarine + Burnt Sienna neutral) connecting cast shadows in crisp sweeps."),
            ("Pass 6 — Drybrush & Calligraphic Accents", "Drag cream/butter consistency over textured peaks for sparkle, bark, foliage flecks & focal darks."),
            ("Pass 7 — Lifted Highlights & Finish", "Damp synthetic flat lifts soft rays; remove tape at 45° outward angle once completely bone dry."),
        ],
        "diagnostics": [
            ("Hard backrun 'cauliflower' blooms", "New wet pigment pushed outward into half-dry edge", "Let layer dry completely before re-wetting OR lift puddles promptly at bead edge with thirsty damp brush."),
            ("Chalky muddy darks", "Mixing 4+ opaque/granulating pigments or overworking wet layers", "Limit each mix to max 2–3 transparent pigments; lay stroke cleanly once and leave it alone."),
            ("Paper buckling & puddle pooling", "Paper too thin (<200gsm) or wood-pulp cellulose", "Switch to 300gsm 100% cotton cold-press stretched with kraft/artist masking tape."),
            ("White paper lost accidentally", "Forgetting negative painting plan", "Do a 3-minute pencil white-map thumbnail first marking every untouched highlight shape."),
        ],
        "drills": [
            ("Novice", "4 wash drills on cotton strips: flat, graded, variegated, and controlled wet-on-wet sheen timing chart."),
            ("Intermediate", "Monochrome indigo/sepia landscape study (3 values only) focusing strictly on drying clocks & hard/soft edges."),
            ("Mastery", "Full-sheet (38×56 cm) atmospheric plein-air/studio painting using split-primary 6-tube palette only."),
        ],
        "rubric": [("Luminosity & Preserved Whites", 25), ("Moisture Timing & Clean Washes", 25), ("Value Contrast & Shadow Cohesion", 20), ("Color Harmony & Zero Mud", 15), ("Edge Control (Wet vs Dry)", 15)],
    },
    "painting_opaque": {
        "label": "Opaque Fine-Art Painting (Oil / Acrylic / Gouache)",
        "theory": (
            "Opaque painting builds physical pigment film where optical layering meets sculptural brushwork. Oil paints cure via slow oxidative "
            "polymerization (allowing days of wet-into-wet blending and Old Master glazing); acrylics coalesce via rapid water evaporation into flexible "
            "waterproof films; gouache dries matte/velvety and reactivates with water. Across all three, mastery depends on **value accuracy before chroma**, "
            "**temperature contrast** (warm light vs cool shadow or vice versa), and **archival structural layering** (fat-over-lean in oils)."
        ),
        "specs": [
            ("Surface Prep", "Triple-primed acrylic gesso (acrylic/oil) or linen sized with rabbit-skin/PVA glue; toned Value 5 imprimatura"),
            ("Fat-over-Lean Rule (Oil)", "Underpainting thinned with solvent → mid-layers straight/little oil → final glazes rich with linseed/stand oil"),
            ("Brush Shapes", "Hog/synthetic flats (architectural planes) · Filberts (soft organic turns) · Rounds (accents) · Palette knife (impasto)"),
            ("Color Mixing Grid", "Arrange palette dark-to-light / warm-to-cool; mix large generous piles before applying to canvas"),
            ("Drying & Varnish", "Acrylic: varnish after 48–72h · Oil: touch dry days, final picture varnish ONLY after 6–12 months cure"),
            ("Lighting Temperature", "Daylight 5000K–5600K high-CRI (95+) easel lamp eliminates yellow indoor color drift"),
        ],
        "formulas": [
            "Temperature Pair Rule: Warm Sunlight (Cadmium Yellow/White) → Cool Sky Shadows (Ultramarine + Burnt Umber/White).",
            "Thick-Over-Thin Rule: Keep shadow areas thin, transparent, and low-chroma; build lit focal planes opaque, thicker, and crisp.",
            "Chroma Economy: Reserve 90%+ intensity pure tube color strictly for 5–10% focal accents surrounded by calibrated grays.",
        ],
        "workflow": [
            ("Pass 1 — Toned Ground (Imprimatura)", "Stain primed surface thinly with Burnt Sienna / Raw Umber wipe to remove intimidating white glare."),
            ("Pass 2 — Accurate Wipe-Out Drawing", "Sketch proportional map with thin dark paint; wipe lit planes with solvent/rag."),
            ("Pass 3 — Big Value Masses", "Block in flat opaque shapes ignoring tiny detail—compare every value against neighboring color value."),
            ("Pass 4 — Midtones & Temperature Shifts", "Step from core shadow toward highlight introducing subtle cool/warm shifts across plane turns."),
            ("Pass 5 — Edge Blending & Softening", "Use clean dry filbert or fan brush to soften secondary turns while leaving crisp focal brush statements."),
            ("Pass 6 — Impasto Focal Highlights", "Load stiff bristle brush generously; drop high-value thick highlights with single decisive touches."),
            ("Pass 7 — Glaze & Signature", "After curing stage, subtle transparent warm/cool glazes unify atmosphere; protect with archival varnish."),
        ],
        "diagnostics": [
            ("Chalky washed-out shadows", "Adding Titanium White into dark shadow mixtures", "Keep shadows rich & transparent using umbers, blues, crimsons—add white ONLY to lit planes/halftones."),
            ("Cracking paint film (Oils)", "Painting lean solvent layer over thick oily layer", "Strictly follow fat-over-lean progression on every subsequent session."),
            ("Over-blended 'plastic' brushwork", "Brushing back and forth 20× on the same spot", "Mix exact value on palette first; lay stroke down confidently once and move on."),
            ("Color looks different tomorrow", "Mixing under warm bulb or acrylic drying-shift (darkens 10–15%)", "Use 5000K daylight bulb; compensate slightly lighter when mixing wet acrylics."),
        ],
        "drills": [
            ("Novice", "Limited Zorn Palette study (Yellow Ochre, Vermilion/Cad Red, Ivory Black, Titanium White) painting a simple fruit/egg."),
            ("Intermediate", "Alla Prima 2-hour still-life comparing shiny metal, matte ceramic, and glass transparency."),
            ("Mastery", "Multi-session Old Master indirect painting: Grisaille value underpainting + transparent glazes + opaque scumbles."),
        ],
        "rubric": [("Value Structure (Grayscale Test)", 25), ("Warm/Cool Temperature Control", 25), ("Confident Brush Economy", 20), ("Chroma Restraint & Focal Pull", 15), ("Archival Technique & Prep", 15)],
    },
    "perspective": {
        "label": "Architectural & Linear Perspective Engineering",
        "theory": (
            "Linear perspective mathematically projects 3D Cartesian space onto a 2D picture plane relative to a single observer's eye level "
            "(Horizon Line) and cone of vision (~60°). Every set of parallel lines receding away converges to a single Vanishing Point (VP). "
            "Mastery extends beyond boxes into inclined planes (stairs/roofs), ellipse degree rotation along cylinder axes, reflected images, "
            "and precise geometric cast shadow projection."
        ),
        "specs": [
            ("Cone of Vision", "Keep primary subjects inside a 60° cone; beyond 60° causes severe fisheye distortion"),
            ("Station Point (SP)", "Observer distance from picture plane directly determines spacing between VP1 and VP2"),
            ("Ellipse Minor Axis", "Minor axis ALWAYS runs perpendicular (90°) to cylinder centerline / aims to VP"),
            ("Ellipse Degree Rule", "Opening grows wider (higher degree °) as ellipse moves farther above or below Horizon Line"),
            ("Line Weight System", "Foreground cut/silhouette = 0.5–0.8mm · Mid planes = 0.3mm · Internal/guide lines = 0.1–0.05mm"),
            ("Shadow Rays", "Light Vanishing Point (LVP) + Ground Light Point (GLP) calculate mathematically accurate cast shadows"),
        ],
        "formulas": [
            "Equal Division X-Method: Draw diagonals of any rectangle in perspective → center intersection defines exact midpoint line in depth.",
            "Duplication Method: Extend ray from front top corner through far-edge midpoint to horizon line → locks equal fence/pillar spacing forever.",
            "3-Point Drama: Add Zenith VP (looking up/heroic) or Nadir VP (looking down/bird's-eye) to taper vertical edges cleanly.",
        ],
        "workflow": [
            ("Pass 1 — Eye Level & Frame", "Set horizon line first (low = heroic scale, middle = eye-level realism, high = overview map)."),
            ("Pass 2 — Station Point & VPs", "Anchor VP1 & VP2 far apart (often off-page!) to prevent cramped pinched cubes."),
            ("Pass 3 — Ground Plan Footprint", "Build accurate 2D floor footprints directly on ground plane before extruding any walls upward."),
            ("Pass 4 — Vertical Extrusion & Heights", "Project vertical height ticks from a single measuring line; transfer heights accurately along VP rays."),
            ("Pass 5 — Organic Forms & Ellipses", "Enclose wheels, arches, domes, and vehicles inside perspective bounding boxes first."),
            ("Pass 6 — Cast Shadow Projection", "Drop vertical from light source onto ground plane (GLP) and cast rays cleanly through object corners."),
            ("Pass 7 — Atmospheric Line Weights", "Ink crisp outer silhouettes boldly; taper interior texture lines toward distant vanishing points."),
        ],
        "diagnostics": [
            ("Pinched exploding box distortion", "VP1 & VP2 placed too close together inside canvas borders", "Push vanishing points well outside the page edges (tape scrap extension tabs if needed)."),
            ("Floating furniture / misaligned figures", "Eye levels of different objects disagree", "Draw a single continuous horizon line; every standing human of equal height shares the horizon across their eyes!"),
            ("Wobbly crooked ellipses", "Drawing rounded rectangles or pointed football corners", "Maintain smooth symmetrical minor/major axes; ghost ellipse with shoulder 3× before marking."),
            ("Flat boring street scenes", "Uniform line thickness everywhere", "Apply weighted foreground silhouette contrast + gradual haze fading toward horizon."),
        ],
        "drills": [
            ("Novice", "250 Rotated Box Challenge: freehand cubes turning in all 3 axes converging to implied off-page VPs."),
            ("Intermediate", "Detailed 2-point minimalist architectural interior with tiled floor, doorway, window, and cast sunlight."),
            ("Mastery", "3-point dramatic urban vista or fantasy citadel with arches, stairs, vehicles, scale figures & cast shadows."),
        ],
        "rubric": [("Vanishing Point Convergence", 30), ("Ellipse & Cylinder Accuracy", 20), ("Scale & Horizon Consistency", 20), ("Line Weight Hierarchy", 15), ("Cast Shadow Precision", 15)],
    },
    "digital": {
        "label": "Digital Illustration & Production Pipeline",
        "theory": (
            "Professional digital art combines traditional drawing fundamentals with non-destructive raster/vector production engineering. "
            "Mastery requires disciplined layer architectures, color-managed displays (sRGB/Display-P3), calibrated stylus pressure curves, "
            "blending modes grounded in light math (Multiply = light attenuation, Screen/Linear Dodge = additive energy, Overlay = contrast shift), "
            "and zooming discipline so artworks hold together at thumbnail scale AND 4K print resolution."
        ),
        "specs": [
            ("Canvas Resolution", "300 DPI minimum for print (A4 = 2480×3508px; A3 = 3508×4961px) · 1920–3840px wide for screen/concept"),
            ("Color Profile", "sRGB IEC61966-2.1 for web/games · CMYK soft-proof check before commercial print"),
            ("Layer Budget", "Keep disciplined groups: 01_BG · 02_Sketch · 03_Flats · 04_Shadows (Multiply) · 05_Light · 06_Polish/FX"),
            ("Tablet Ergonomics", "Configure smooth S-curve stylus pressure + quick undo/brush-size/flip-canvas hotkeys"),
            ("Grayscale Value Check", "Top-most layer filled Pure Black set to 'Color' blend mode—toggle ON every 15 min!"),
            ("Export Pipeline", "Master layered .PSD/.ORA archive + lossless .PNG / optimized .WEBP web delivery"),
        ],
        "formulas": [
            "60 / 30 / 10 Color Law: 60% dominant ambient hue · 30% secondary support · 10% peak-saturation focal accent.",
            "Ambient Occlusion Multiply: Soft dark cool tint at 25–45% opacity tucked solely into contact crevices.",
            "Canvas Flip Rule: Mirror canvas horizontally every 10–15 minutes to break brain adaptation and fix leaning anatomy.",
        ],
        "workflow": [
            ("Pass 1 — Value Thumbnails (4–6×)", "Design tiny 3-value grayscale compositions (150px wide) to lock read & mood in 15 min."),
            ("Pass 2 — Clean Construction Lineart", "Refined silhouette line layer with weighted outer contour vs thin internal creases."),
            ("Pass 3 — Clipped Local Flats", "Fill clean solid shapes per object/material on separate alpha-locked layers for instant recoloring."),
            ("Pass 4 — Multiply Shadow Architecture", "Clip a single Multiply layer (cool gray/indigo) carving unified cast & core shadows."),
            ("Pass 5 — Direct Light & Bounce", "Paint warm key light planes, subtle cool rim lights, and bounce tint on dedicated Overlay/Add layers."),
            ("Pass 6 — Edge Polish & Overpaint", "Flatten copy to merge over lines cleanly; paint tactile material textures & atmospheric depth."),
            ("Pass 7 — Color Grading & Final Export", "Subtle Levels/Curves contrast tweak, chromatic restraint check, export clean master archive."),
        ],
        "diagnostics": [
            ("Airbrushed muddy 'beginner digital' look", "Overusing giant soft round brush everywhere", "Switch 80% of strokes to hard/textured chalk/square brushes; reserve soft airbrush strictly for smooth atmosphere."),
            ("Over-saturated neon eyesore", "Picking colors from top-right corner of HSV picker", "Live inside mid-low saturation zones (20–55%); save 80%+ saturation purely for tiny glow focal points."),
            ("Crooked lopsided anatomy/eyes", "Working zoomed in at 300% without checking whole frame", "Keep a tiny 100% Navigator window open and flip horizontally continuously."),
            ("Messy uneditable 120-layer soup", "Painting randomly without layer naming or grouping", "Lock strict 6-folder naming structure + merge redundant passes regularly."),
        ],
        "drills": [
            ("Novice", "20 Material Spheres sheet (metal, glass, jelly, wood, fur, gold, velvet, water, lava, stone)."),
            ("Intermediate", "4-thumbnail Color Key exploration of one single scene (Dawn, Noon, Storm, Neon Night)."),
            ("Mastery", "Portfolio-ready keyframe/character splash sheet with callouts, turnaround, material notes & 4K render."),
        ],
        "rubric": [("Thumbnail Silhouette & Readability", 25), ("Grayscale Value Hierarchy", 25), ("Color Key & Saturation Economy", 20), ("Edge Variety & Brush Craft", 15), ("Pipeline / Layer Cleanliness", 15)],
    },
    "traditional": {
        "label": "Traditional & Heritage Decorative Art Craft",
        "theory": (
            "Heritage visual traditions—Madhubani, Warli, Tanjore, Miniature, Mandala, Rangoli, and Calligraphy—encode centuries of geometric "
            "precision, rhythmic repetition, mineral pigment chemistry, and sacred visual storytelling. Rather than random improvisation, mastery "
            "relies on **exact compass/grid construction**, **uniform line-weight consistency**, **balanced positive-to-negative motif density**, "
            "and **deliberate historical iconography**."
        ),
        "specs": [
            ("Precision Guides", "Metal bow compass, 360° protractor, light 2H division ticks erased gently post-ink"),
            ("Line Weight Standard", "Primary double borders = 0.5–0.8mm · Inner motif fill = 0.1–0.2mm waterproof pigment archival ink"),
            ("Pigment & Ground", "Handmade cotton/wasli/terracotta paper, opaque mineral/poster/gouache pigments, fine #000–#2 rounds"),
            ("Symmetry Math", "Divide radial circles evenly into 8 (45°), 12 (30°), 16 (22.5°), or 24 (15°) sectors before inking"),
            ("Pattern Rhythm", "Alternate Dense → Breathing Space → Bold Geometric Border for museum-grade visual rest"),
            ("Nib/Brush Angle", "Maintain steady 45°–55° broad-edge calligraphy angle (or vertical 90° for crisp mandala dots)"),
        ],
        "formulas": [
            "Double-Outline Rule (Madhubani): Outer structural contour + parallel inner micro-line + rhythmic kachni hatching fill.",
            "Warli Human Ratio: Twin opposing triangles meeting at apex (balanced chest & waist) + circle head + dynamic stick limbs.",
            "Calligraphy Rhythm: Thick downward stroke (full pressure) ↔ hairline upward stroke (zero pressure) at identical slant angle (52°).",
        ],
        "workflow": [
            ("Pass 1 — Geometric Grid / Border", "Anchor center point, concentric rings, margin borders, and equal degree rays lightly in 2H."),
            ("Pass 2 — Primary Motif Placement", "Block in major narrative/floral/sacred figures evenly around visual balance axes."),
            ("Pass 3 — Double Outline & Contours", "Ink bold primary boundaries steadily with consistent nib speed and smooth breath control."),
            ("Pass 4 — Flat Base Pigments", "Lay opaque heritage hues cleanly edge-to-edge without watery overlaps."),
            ("Pass 5 — Intricate Micro-Fill Patterns", "Execute concentric hatching, dots, petals, and wave repeats in rhythmic counter-balance."),
            ("Pass 6 — Gold/Accent Relief (where apt)", "Add metallic highlights, dot-work pearls, or crisp white accents."),
            ("Pass 7 — Guide Cleanup & Seal", "Wait 100% dry, gently erase 2H construction lines with soft vinyl, flatten under clean weight."),
        ],
        "diagnostics": [
            ("Lopsided uneven radial symmetry", "Freehand guessing sectors without protractor ticks", "Always mark exact degree divisions on pencil outer ring first; ink outward ring-by-ring."),
            ("Ink smudging / bleeding feathers", "Dragging palm across wet ink or absorbent cheap paper", "Work top-left to bottom-right (opposite dominant hand) on smooth heavyweight archival card."),
            ("Crowded exhausting pattern", "Equal tiny density everywhere with zero bold shapes", "Group dark solid silhouettes opposite airy negative space so main motif reads from 3 meters."),
            ("Shaky hesitant calligraphic swells", "Drawing slow cramped wrist curves", "Pull smooth rhythmic whole-arm ovals; practice 5 min drills on guide grid before art sheet."),
        ],
        "drills": [
            ("Novice", "2 full pages of evenly spaced radial petals, double-lines, and parallel kachni hatches at 0.2mm precision."),
            ("Intermediate", "Complete A4 symmetrical Mandala / Warli village frieze / Madhubani fish pair maintaining clean ink margins."),
            ("Mastery", "Exhibition A3 heritage composition integrating complex narrative border, balanced color harmony & archival pigment."),
        ],
        "rubric": [("Geometric Symmetry & Grid Accuracy", 25), ("Line Consistency & Ink Discipline", 25), ("Pattern Rhythm & Density Balance", 20), ("Cultural/Motif Authenticity", 15), ("Cleanliness & Zero Smudges", 15)],
    },
    "sculpture": {
        "label": "Sculpture, Ceramics & 3D Form Engineering",
        "theory": (
            "Three-dimensional sculpture exists under real-world shifting daylight from **every 360° viewpoint simultaneously**. "
            "Structural integrity starts with an engineered internal **armature** resisting gravity and clay shrinkage. "
            "Aesthetic realism develops strictly from **Center of Gravity → Big Geometric Masses → Interlocking Muscle/Plane Transitions → "
            "Surface Tool Texture**. Never carve surface wrinkles or eyes before all 8 compass silhouettes balance convincingly."
        ),
        "specs": [
            ("Armature Ratio", "Twisted aluminum/steel wire firmly bolted to rigid base; leave 15–20% shrinkage/clay thickness buffer"),
            ("Clay Moisture Control", "Plastic leather-hard stage holds crisp planes; mist lightly & wrap airtight between sessions"),
            ("Tool Kit", "Loop/ribbon tools (subtractive carving) · Wood modeling tools · Metal kidney rib · Calipers · Turntable"),
            ("Rotation Cadence", "Rotate turntable 45° every 10–15 minutes to catch lopsided profile drift immediately"),
            ("Ceramic Wall Rule", "Hollow thick sculptures (>2cm) & score-slip-compress every join to avoid kiln explosions"),
            ("Kiln / Curing", "Slow bone-dry stage (days) before bisque/bake per exact clay brand firing cone/temp spec"),
        ],
        "formulas": [
            "360° Silhouette Law: Turn piece into strong backlight—every angle must read dynamically without confusing merged limbs.",
            "Planes Before Polish: Treat rounded heads/torsos as crisp angular facets first; smooth rounding is the final 15% only.",
            "Weight & Plumb Line: Head pit-of-neck vertical plumb line falls directly over weight-bearing foot in standing poses.",
        ],
        "workflow": [
            ("Pass 1 — Armature & Plumb Stand", "Engineer rigid wire skeleton anchored securely to wooden plinth matching exact anatomical ratios."),
            ("Pass 2 — Primary Mass Blocking", "Pack firm clay wedges establishing ribcage egg, pelvis block, cranial sphere—zero surface smoothing yet."),
            ("Pass 3 — 8-View Silhouette Check", "Rotate full 360° measuring landmark heights with calipers against reference sheet."),
            ("Pass 4 — Secondary Structural Planes", "Sculpt bony landmarks (brow ridge, zygoma, sternum, clavicle, iliac crest, patella)."),
            ("Pass 5 — Connecting Rhythms", "Bridge anatomical volumes with directional strips along muscle flow lines."),
            ("Pass 6 — Fine Surface & Focal Texture", "Refine eyelids/creases/drapery using micro-loop tools and soft damp brush/solvent feathering."),
            ("Pass 7 — Drying / Firing / Patina", "Hollow if ceramic, slow-dry evenly under loose plastic, cure/fire, apply matte patina or bronze finish."),
        ],
        "diagnostics": [
            ("Sculpture leans or collapses forward", "Weak unsupported armature or shifted center of gravity", "Reinforce central pipe stem inside plinth and counter-balance head/pelvis plumb line."),
            ("Cracks during drying / kiln firing", "Air bubbles, uneven wall thickness, or un-scored joins", "Wedge clay thoroughly, hollow thick cores evenly, score+slip joints, dry slowly under draped plastic."),
            ("Puffy 'marshmallow' inflated face", "Skipping sharp underlying bone planes and smoothing too early", "Flatten temples, side cheeks, chin planes sharply using flat wooden modeling tool."),
            ("Flat front, broken profile", "Working solely from front view", "Mandate 45° turntable rotation timer every 10 minutes."),
        ],
        "drills": [
            ("Novice", "Sculpt 3 sharp planar primitives (cube, cylinder, simplified Asaro plane head) at 15cm scale."),
            ("Intermediate", "Life-proportion 1:1 anatomical ear, eye-socket, or hand study measuring landmarks with calipers."),
            ("Mastery", "Full 360° balanced figure/bust with museum armature, crisp planar rhythm, refined patina finish."),
        ],
        "rubric": [("360° Balance & Plumb Gravity", 25), ("Landmark Proportions & Caliper Check", 25), ("Crisp Planar Structure", 20), ("Silhouette Drama & Rhythm", 15), ("Structural Integrity & Surface", 15)],
    },
    "anatomy": {
        "label": "Human Anatomy & Dynamic Figure Drawing",
        "theory": (
            "The human figure fuses **kinetic gesture** (emotional force curve) with **biomechanical engineering** (rigid skeleton levers + "
            "contracting muscle slings wrapping across joints). A 7.5–8 head adult canon anchors proportions, while contrapposto tilts the "
            "ribcage opposite the pelvis to balance gravity over one planted foot. Great figure artists memorize **insertion/origin landmarks** "
            "(clavicle, sternum, iliac crest, scapula, trochanter) rather than memorizing inflated comic bumps."
        ),
        "specs": [
            ("Adult Proportion Canon", "7.5–8 heads tall · Halfway mark = pubic symphysis · Elbow aligns near waist/bottom rib · Wrist near mid-pelvis"),
            ("Ribcage & Pelvis Boxes", "Ribcage ≈ 1.5 heads tall egg/box · Pelvis ≈ 1 head tall wedge · Spine links both in natural S-curve"),
            ("Gesture Timing Ladder", "30 sec (line of action) · 2 min (ribcage/pelvis tilt) · 5 min (major volumes) · 20+ min (anatomy & shadow)"),
            ("Contrapposto Principle", "When weight stands on right leg → right hip rises, left hip drops; shoulders tilt opposite to balance!"),
            ("Foreshortening Tool", "Construct overlapping cylinder coils ('coil-wrapping') to convey limbs coming directly toward viewer"),
            ("Major Bone Landmarks", "7th cervical vertebra, clavicle bow, rib arch, ASIS hip points, great trochanter, patella, malleoli ankles"),
        ],
        "formulas": [
            "CSI Force Rule: Build every energetic curve from clean C-curves, S-curves, or decisive Straight thrusts (avoid limp wobbles).",
            "Pinch & Stretch: Bent torso side pinches/folds tightly; opposite side stretches smooth and long.",
            "Rhythm Overlap: Upper arm cylinders wrap behind/over forearm masses—curved cross-contours sell 3D direction instantly.",
        ],
        "workflow": [
            ("Pass 1 — Line of Action & Plumb", "One sweeping C/S curve from skull to weight-bearing foot capturing attitude in 5 seconds."),
            ("Pass 2 — Tilt Axes (Shoulders/Hips)", "Plot opposing angle lines across clavicles and iliac crests."),
            ("Pass 3 — Cranium, Ribcage & Pelvis", "Anchor 3D oriented boxes/eggs along spine curve showing exact yaw & pitch."),
            ("Pass 4 — Cylinder Limbs & Joints", "Connect shoulder/hip balls with tapering cylinders; lock knees/elbows/ankles cleanly."),
            ("Pass 5 — Landmark Muscle Groups", "Wrap deltoid, pectoralis, latissimus, quads, calves along insertion paths—not isolated ovals."),
            ("Pass 6 — Gesture Shadow Mass", "Drop unified shadow side separating light/dark anatomy planes."),
            ("Pass 7 — Focal Polish & Line Weight", "Emphasize weight-bearing compression side with crisp thick strokes; keep light side delicate."),
        ],
        "diagnostics": [
            ("Stiff mannequin / robot figure", "Skipping line of action and keeping shoulders/hips horizontal", "Begin EVERY pose with a dramatic single C/S curve; exaggerate tilt by 15%."),
            ("Floating off-balance pose", "Center-of-gravity plumb line misses the planted foot", "Drop straight vertical line from pit of neck down to floor—planted foot must straddle it."),
            ("Bubble-gum inflated muscles", "Drawing lumpy curves without skeletal attachment points", "Locate hard bony landmarks FIRST (elbow, knee, ankle, hip) then string muscles cleanly between them."),
            ("Short stubby legs / giant head", "Miscounting midpoint on torso instead of pubic bone", "Always check exact 50% halfway mark at pelvis base before locking legs."),
        ],
        "drills": [
            ("Novice", "50 × 60-second gesture poses capturing pure line of action + opposing shoulder/hip tilts."),
            ("Intermediate", "20 × 5-minute mannequin box constructions in extreme foreshortened camera angles."),
            ("Mastery", "3-hour sustained life/photo study integrating accurate skeleton, muscular planes & chiaroscuro value."),
        ],
        "rubric": [("Gesture Energy & Line of Action", 25), ("Gravity & Contrapposto Balance", 20), ("Box Construction & Perspective", 20), ("Anatomical Landmarks & Insertion", 20), ("Shadow Mass & Line Economy", 15)],
    },
    "composition": {
        "label": "Composition, Visual Design & Notan Theory",
        "theory": (
            "Composition choreographs where the viewer's eye enters, lingers, rests, and loops inside a 2D picture plane. Masterworks succeed "
            "at postage-stamp size via **Notan** (2- and 3-value abstract black/white shape design), asymmetric balance (Rule of Thirds / Golden "
            "Ratio φ ≈ 1:1.618), deliberate leading lines, unequal rhythmic spacing (Big / Medium / Small), and clear contrast concentration "
            "around a single undisputed focal point."
        ),
        "specs": [
            ("Rule of Thirds", "Divide frame 3×3; place dominant focal anchor on 1 of 4 intersections—avoid dead-center symmetry unless intentional"),
            ("Golden Ratio (φ)", "1 : 1.618 harmonic proportion; spiral guides organic inward eye flow"),
            ("Notan Reduction", "Compress entire image to 2 values (Pure Black + Pure White) or 3 values (Black/Gray/White)"),
            ("Horizon Split", "Place horizon at 1/3 (emphasize grand sky) or 2/3 (emphasize rich foreground)—avoid exact 50/50 split"),
            ("Big / Medium / Small", "Vary shape sizes, object intervals, and cluster counts (odd groups: 3, 5, 7 feel natural)"),
            ("Contrast Magnet", "Highest light-against-dark contrast + sharpest edge + peak saturation belong together at ONE focal spot"),
        ],
        "formulas": [
            "60 / 30 / 10 Area Law: 60% quiet restful value · 30% supporting mass · 10% intense focal spark.",
            "Leading Line Loop: Aim roads, shadows, gaze, and branches inward—block escaping corners with gentle dark vignettes.",
            "Tangency Elimination: Either overlap objects decisively (depth!) OR separate them clearly—never barely kiss edges!",
        ],
        "workflow": [
            ("Pass 1 — Emotional Thesis", "Define ONE sentence: what mood/story must read in 0.5 seconds?"),
            ("Pass 2 — 6 Mini Thumbnails (5×8cm)", "Test radically different croppings, camera heights & horizon positions in 2-value Notan."),
            ("Pass 3 — Big-Medium-Small Design", "Check that no two shapes share identical size or monotonous repeating spacing."),
            ("Pass 4 — Value Key Assignment", "Pick High-Key (airy light), Low-Key (moody dark), or Full-Key dramatic lighting scheme."),
            ("Pass 5 — Tangency Audit", "Eliminate awkward edge kisses, poles sprouting from heads, and diagonal frame-corner traps."),
            ("Pass 6 — Edge & Focal Routing", "Concentrate sharpest contrast at primary focal hub; soften competing secondary corners."),
            ("Pass 7 — Squint & 3-Meter Test", "Verify silhouette reads cleanly from across the room before final rendering."),
        ],
        "diagnostics": [
            ("Boring stagnant frame", "Subject glued dead center with 50/50 horizon split", "Shift focal intersection to 1/3 offset and lower/raise horizon decisively."),
            ("Cluttered chaotic read", "Competing high contrast dots scattered across all 4 corners", "Calm secondary regions into unified quiet midtones; keep peak contrast at ONE hub."),
            ("Flat stuck-together depth", "Unintentional tangent edges touching", "Push overlapping foreground object decisively in front or widen breathing gap."),
            ("Eye flies off edge", "Bright object or pointing arrow aimed straight out of border", "Angle shadows/edges back toward center to close the viewing loop."),
        ],
        "drills": [
            ("Novice", "Analyze 5 Old Master paintings by reducing each into a crisp 3-value Notan ink thumbnail."),
            ("Intermediate", "Recompose ONE single still-life setup into 6 totally different moods via thumbnails (Peace, Tension, Scale, etc.)."),
            ("Mastery", "Execute complete exhibition piece strictly guided by approved Notan + Golden Ratio overlay."),
        ],
        "rubric": [("Notan 2-Value Readability", 25), ("Focal Point Hierarchy & Contrast", 25), ("Big-Medium-Small Rhythm", 20), ("Edge Flow & Zero Tangencies", 15), ("Emotional Storytelling", 15)],
    },
}


def _pick_pack_key(course_title: str, lesson_title: str, plate_key: str) -> str:
    hay = f"{course_title} {lesson_title} {plate_key}".lower()
    if any(k in hay for k in ["portrait", "loomis", "facial", "eye ", "nose ", "lip ", "ear ", "hair ", "head ", "face ", "skin", "expression"]):
        return "portrait"
    if any(k in hay for k in ["watercolor", "ink wash", "wash", "brush pen"]):
        return "watercolor"
    if any(k in hay for k in ["oil painting", "acrylic", "gouache", "tempera", "poster", "encaustic", "fresco"]):
        return "painting_opaque"
    if any(k in hay for k in ["perspective", "architect"]):
        return "perspective"
    if any(k in hay for k in ["digital", "concept", "character", "comic", "manga", "anime", "vector", "pixel", "3d art", "matte", "environment", "game art"]):
        return "digital"
    if any(k in hay for k in ["mandala", "zentangle", "doodle", "folk", "madhubani", "warli", "tanjore", "miniature", "rangoli", "calligraphy", "lettering", "textile", "mural", "glass", "fabric", "pottery painting"]):
        return "traditional"
    if any(k in hay for k in ["sculpture", "clay", "pottery", "origami", "paper craft", "linocut", "woodcut", "printmaking"]):
        return "sculpture"
    if any(k in hay for k in ["anatomy", "figure", "gesture", "animal", "wildlife", "fashion"]):
        return "anatomy"
    if any(k in hay for k in ["composition", "landscape", "abstract", "contemporary", "still life", "mixed media", "collage", "photography", "botanical"]):
        return "composition"
    if "charcoal" in hay or "conte" in hay:
        return "charcoal"
    return "graphite"


def build_master_guide(course_title: str, lesson_title: str, plate_key: str, level_number: int, step_order: int, tools: list) -> dict:
    pack_key = _pick_pack_key(course_title, lesson_title, plate_key)
    pack = DISCIPLINE_PACKS[pack_key]
    lvl = max(1, min(7, int(level_number or 1)))
    level_focus = {
        1: "Biomechanics, material calibration, safe posture, and clean first marks without rushing.",
        2: "Repeatable control, consistent stroke confidence, basic geometric proportion, and uncluttered shapes.",
        3: "True observational sighting, unified value/color families, and disciplined light/shadow mapping.",
        4: "Complete cohesive studies uniting focal hierarchy, edge variety, and accurate medium behavior.",
        5: "Complex multi-element scenes, advanced material physics, subtle temperature shifts, and refinement.",
        6: "Exhibition-grade craftsmanship, ruthless diagnostic self-critique, and expressive command.",
        7: "Signature artistic identity, cohesive museum/client portfolio series, and archival mastery.",
    }[lvl]

    step_emphasis = {
        1: "Studio Setup, Material Science & Calibration",
        2: "Core Visual Physics, Ratios & Technical Theory",
        3: "Execution Protocol & Guided Applied Workflow",
        4: "Diagnostic Critique: Root Causes & Pro Fixes",
        5: "Capstone Polish, Archival Finish & Evaluation Rubric",
    }.get(step_order, "Conservatory Master Study")

    # Surface the exact tools configured on the lesson alongside pack specs
    specs = [{"name": k, "value": v} for k, v in pack["specs"]]
    if tools:
        specs.insert(0, {"name": "Lesson Tool Kit", "value": ", ".join(tools[:6])})

    return {
        "discipline": pack["label"],
        "level_number": lvl,
        "level_focus": level_focus,
        "step_emphasis": step_emphasis,
        "simple_summary_ta": (
            f"எளிய சாராம்சம்: '{lesson_title}' பாடத்தை முதல்ல மேல உள்ள Motion Video-ல ஈஸியா புரிஞ்சுக்கோங்க — "
            "அப்புறம் கீழே உள்ள Deep Masterclass Tabs-ல Pro Level Science, Exact Measurements, Workflow & Diagnostics-ஐ ஆழமாகக் கத்துக்கோங்க!"
        ),
        "technical_theory": (
            f"[{step_emphasis} · Level {lvl}/7] {pack['theory']}\n\n"
            f"Applied specifically to '{lesson_title}': {level_focus}"
        ),
        "specs": specs,
        "formulas": pack["formulas"],
        "pro_workflow": [{"phase": ph, "detail": dt} for ph, dt in pack["workflow"]],
        "diagnostics": [{"problem": pr, "cause": ca, "fix": fx} for pr, ca, fx in pack["diagnostics"]],
        "drills": [{"tier": tr, "task": tk} for tr, tk in pack["drills"]],
        "rubric": [{"criterion": cr, "weight": wt} for cr, wt in pack["rubric"]],
    }
