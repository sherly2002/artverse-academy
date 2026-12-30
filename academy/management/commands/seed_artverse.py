from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from academy import models


LEVEL_DEFS = [
    (1, "Absolute Beginner", "Understand essential materials, ergonomics, tools, and simple foundational marks."),
    (2, "Basic Skills", "Build hand-eye coordination, stroke control, primitive shapes, and clean layouts."),
    (3, "Foundation", "Strengthen proportions, observational accuracy, value control, and core medium techniques."),
    (4, "Intermediate", "Produce complete cohesive artworks with convincing light, edges, and surface feel."),
    (5, "Advanced", "Handle multi-object scenes, expressive realism, and demanding technical workflows."),
    (6, "Expert", "Execute exhibition-caliber works with confident visual storytelling and refinement."),
    (7, "Professional Mastery", "Cultivate original artistic voice, cohesive portfolio series, and client-ready standards."),
]


CATEGORIES = [
    ("drawing-mediums", "Drawing Mediums", "Classic and contemporary dry and ink drawing instruments from graphite to silverpoint.", "mediums", 1),
    ("painting-mediums", "Painting Mediums", "Fluid water-based, opaque, oil, wax, and digital painting disciplines.", "mediums", 2),
    ("traditional-decorative", "Traditional & Decorative Art", "Heritage folk traditions, sacred geometry, lettering, and artisanal surface crafts.", "mediums", 3),
    ("digital-art", "Digital Art", "Industry-standard illustration, concept, character, manga, 3D, and game production art.", "mediums", 4),
    ("other-disciplines", "Other Art Disciplines", "Sculpture, ceramics, printmaking, mixed media, photography, botanical, and architecture.", "mediums", 5),
    ("fundamentals", "Art Fundamentals", "The core visual grammar underlying every drawing, painting, and sculpture discipline.", "fundamentals", 6),
    ("specialized-courses", "Specialized Art Courses", "Focused mastery tracks for portraiture, anatomy, nature, architecture, and movements.", "specialized", 7),
    ("portrait-academy", "Portrait Master Academy", "Dedicated conservatory curriculum covering head construction to hyperrealistic portraiture.", "portrait", 8),
]


MEDIUMS_DATA = {
    "drawing-mediums": [
        ("Graphite Pencil Drawing", "graphite_basics", ["2H–8B pencils", "Kneaded eraser", "150gsm tooth paper", "Blending stump"]),
        ("Charcoal Drawing", "shading_sphere", ["Willow & compressed charcoal", "Chamois cloth", "Newsprint/charcoal paper", "Kneaded eraser"]),
        ("Colored Pencil Drawing", "color_wheel", ["Artist wax/oil colored pencils", "Hot-press paper", "Sharpener", "Colorless blender"]),
        ("Pastel Pencil Drawing", "shading_sphere", ["Pastel pencils", "Sanded pastel paper", "Soft brush", "Fixative"]),
        ("Soft Pastel", "watercolor_wash", ["Soft pastel sticks", "Toned sanded paper", "Glassine sheets", "Workable fixative"]),
        ("Oil Pastel", "color_wheel", ["Artist oil pastels", "Heavy textured paper", "Palette knife", "Stiff brush"]),
        ("Conte Crayon", "gesture_figure", ["Sanguine, sepia, black & white Conte", "Toned cotton paper", "Sandpaper block"]),
        ("Ink Drawing", "line_control", ["Fineliners 0.05–0.8", "India ink", "Bristol smooth paper", "HB pencil"]),
        ("Pen and Ink", "line_control", ["Dip pen & nibs", "Waterproof ink", "Hot-press watercolor paper", "Blotter"]),
        ("Ballpoint Pen Art", "line_control", ["Archival ballpoint pens", "Smooth sketchbook", "Light tissue"]),
        ("Marker Drawing", "digital_layers", ["Alcohol markers (cool/warm grays + hues)", "Marker bleedproof pad", "Fineliner"]),
        ("Brush Pen Drawing", "line_control", ["Flexible nylon/sable brush pen", "Smooth Bristol", "Draft pencil"]),
        ("Silverpoint Drawing", "forms_3d", ["Silver stylus", "Gesso-prepared board", "Cotton gloves"]),
    ],
    "painting-mediums": [
        ("Watercolor Painting", "watercolor_wash", ["Transparent pan/tube watercolors", "300gsm cold-press cotton paper", "Round #8 & flat #12"]),
        ("Gouache Painting", "watercolor_wash", ["Designer gouache tubes", "Mixed media/cold-press paper", "Flat synthetic brushes"]),
        ("Acrylic Painting", "color_wheel", ["Heavy-body acrylics", "Gessoed canvas", "Hog/synthetic flats", "Stay-wet palette"]),
        ("Oil Painting", "shading_sphere", ["Artist oil colors", "Linseed oil & solvent", "Primed linen/canvas", "Filbert brushes"]),
        ("Tempera Painting", "color_wheel", ["Egg tempera pigments", "Gesso panel", "Fine sable rounds", "Mixing dish"]),
        ("Poster Colour", "color_wheel", ["Matte poster colour jars", "Cartridge paper", "Flat washes brushes"]),
        ("Watercolor Brush Pen", "watercolor_wash", ["Water-based brush pens", "Water brush", "Cold-press pad"]),
        ("Ink Wash", "watercolor_wash", ["Sumi/India ink", "Bamboo brush", "Rice or cold-press paper", "Ceramic dishes"]),
        ("Encaustic Painting", "sculpture_form", ["Beeswax medium", "Dammar resin", "Pigment sticks", "Birch panel", "Heat tool"]),
        ("Digital Painting", "digital_layers", ["Graphics tablet/stylus", "Layered painting software", "Calibrated monitor"]),
        ("Fresco Painting", "composition_thirds", ["Slaked lime putty", "Marble dust", "Earth pigments", "Plaster trowel"]),
    ],
    "traditional-decorative": [
        ("Calligraphy", "line_control", ["Pointed/broad-edge nib", "Calligraphy ink", "Guideline pad"]),
        ("Hand Lettering", "line_control", ["Brush pens", "Fineliners", "Grid dot notebook", "Ruler"]),
        ("Mandala Art", "mandala_grid", ["Compass", "Protractor", "Archival fineliners", "Heavy smooth card"]),
        ("Zentangle", "mandala_grid", ["3.5x3.5 cotton tiles", "0.1 micron pen", "Tortillon", "2B pencil"]),
        ("Doodle Art", "line_control", ["Gel/fineliner pens", "Smooth sketchbook", "White gel pen"]),
        ("Folk Art", "mandala_grid", ["Gouache/acrylic paints", "Detail round brushes", "Heavyweight board"]),
        ("Madhubani Art", "mandala_grid", ["Black waterproof pen", "Natural/acrylic pigments", "Handmade paper"]),
        ("Warli Art", "mandala_grid", ["White poster/acrylic paint", "Terracotta/brown primed paper", "Fine #00 brush"]),
        ("Tanjore Painting", "composition_thirds", ["Wooden board", "Gold foil sheets", "Muck paste", "Stones & pigments"]),
        ("Miniature Painting", "eye_anatomy", ["Wasli paper", "Squirrel-hair #000 brush", "Opaque mineral pigments"]),
        ("Mural Art", "composition_thirds", ["Exterior/interior acrylics", "Masonry primer", "Grid chalk line", "Wide brushes"]),
        ("Glass Painting", "color_wheel", ["Clear glass panel", "Outliner paste", "Solvent/water glass paints"]),
        ("Fabric Painting", "color_wheel", ["Textile acrylics", "Medium binder", "Natural cotton cloth", "Palette knife"]),
        ("Pottery Painting", "sculpture_form", ["Bisque clay piece", "Underglazes", "Soft round brushes", "Clear glaze"]),
        ("Rangoli Art", "mandala_grid", ["Colored marble/rice powder", "Chalk guide", "Sieve cone"]),
    ],
    "digital-art": [
        ("Digital Illustration", "digital_layers", ["Pen display/tablet", "Vector & raster brushes", "Reference board"]),
        ("Digital Painting Studio", "digital_layers", ["Pressure-sensitive stylus", "Custom brush pack", "Color-managed display"]),
        ("Concept Art", "perspective_grid", ["Tablet", "3D blockout tool", "Value thumbnail templates"]),
        ("Character Design", "gesture_figure", ["Stylus", "Turnaround sheet template", "Palette swatch sheet"]),
        ("Comic Art", "composition_thirds", ["Panel grid template", "Inking brushes", "Screentone patterns"]),
        ("Manga Drawing", "eye_anatomy", ["G-pen brush/nib", "Screentones", "B4 manuscript grid"]),
        ("Anime Drawing", "eye_anatomy", ["Cel-shading layers", "Smooth ink stabilizer", "Color key sheets"]),
        ("Vector Art", "forms_3d", ["Bezier pen tool", "Grid snapping", "Path boolean tools"]),
        ("Pixel Art", "forms_3d", ["1px grid canvas", "Indexed 16–32 color palette", "Dithering brushes"]),
        ("3D Art", "forms_3d", ["3D modeling suite", "Sculpting tablet", "PBR material library"]),
        ("Matte Painting", "perspective_grid", ["Compositing layers", "Photo texture library", "Atmospheric brushes"]),
        ("Digital Portrait", "loomis_head", ["Soft/textured brushes", "Liquify/transform tools", "Value check layer"]),
        ("Environment Design", "perspective_grid", ["1/2/3-pt perspective grids", "Atmospheric fog layers", "Custom foliage brushes"]),
        ("Game Art", "digital_layers", ["UV layout grids", "Texture baker", "Stylized/PBR shader preview"]),
    ],
    "other-disciplines": [
        ("Sculpture", "sculpture_form", ["Armature wire", "Wood stand", "Calipers", "Loop & ribbon tools"]),
        ("Clay Modelling", "sculpture_form", ["Polymer/oil/water clay", "Wooden ribs", "Pin tool", "Sponge"]),
        ("Pottery", "sculpture_form", ["Stoneware clay", "Wire cutter", "Metal rib", "Banding wheel/wheel"]),
        ("Paper Craft", "forms_3d", ["Cardstock 180–300gsm", "Bone folder", "Precision knife", "Cutting mat"]),
        ("Origami", "mandala_grid", ["Square kami/washi paper", "Bone folder", "Ruler"]),
        ("Printmaking", "line_control", ["Brayer roller", "Block printing ink", "Baren", "Cotton rag paper"]),
        ("Linocut", "line_control", ["Linoleum block", "U & V gouges", "Bench hook", "Relief ink"]),
        ("Woodcut", "line_control", ["Birch/pearwood plank", "Carving knives & chisels", "Japanese baren"]),
        ("Mixed Media", "composition_thirds", ["Gesso", "Heavy substrate", "Collage ephemera", "Acrylics/pastels"]),
        ("Collage Art", "composition_thirds", ["Archival matte medium", "Found papers", "Scissors & scalpel"]),
        ("Textile Art", "mandala_grid", ["Natural fabrics", "Embroidery floss", "Hoop", "Fabric dyes"]),
        ("Art Photography", "composition_thirds", ["Manual camera/phone", "Diffuser/reflector", "Tripod"]),
        ("Fashion Illustration", "gesture_figure", ["9-head croquis pad", "Markers & colored pencils", "Fineliners"]),
        ("Botanical Illustration", "forms_3d", ["Hot-press paper", "Magnifier", "Fine graphite & watercolor"]),
        ("Architectural Illustration", "perspective_grid", ["T-square/ruler", "Drafting fineliners", "Copic grays/wash"]),
    ],
}


FUNDAMENTALS_TOPICS = [
    ("Drawing Lines", "line_control", ["line_control"], "Pull deliberate straight, curved, and rhythmic lines from the shoulder."),
    ("Line Control", "line_control", ["line_control"], "Modulate weight, pressure, speed, and taper to convey spatial depth."),
    ("Basic Shapes", "forms_3d", ["shape_accuracy"], "See every complex object as circles, ovals, squares, and triangles."),
    ("Three-Dimensional Forms", "forms_3d", ["shape_accuracy", "perspective"], "Transform flat shapes into spheres, cubes, cylinders, and cones."),
    ("Form Construction", "forms_3d", ["shape_accuracy", "proportion"], "Combine, intersect, and stack simple volumes accurately."),
    ("Light and Shadow", "shading_sphere", ["shading", "value_control"], "Divide light family from shadow family around a single key light."),
    ("Cast Shadows", "shading_sphere", ["shading", "perspective"], "Project accurate cast shadows across ground planes using light rays."),
    ("Core Shadows", "shading_sphere", ["shading", "blending"], "Locate the darkest terminator band and preserve reflected bounce light."),
    ("Perspective Drawing", "perspective_grid", ["perspective"], "Understand eye level, picture plane, convergence, and foreshortening."),
    ("One-Point Perspective", "perspective_grid", ["perspective"], "Construct interiors, corridors, and frontal views to one vanishing point."),
    ("Two-Point Perspective", "perspective_grid", ["perspective"], "Draw angular architecture and rotated forms with two vanishing points."),
    ("Three-Point Perspective", "perspective_grid", ["perspective"], "Convey dramatic low-angle worm's-eye and high-angle bird's-eye depth."),
    ("Proportions", "loomis_head", ["proportion", "observation"], "Use comparative sighting, plumb lines, and anchor ratios accurately."),
    ("Composition", "composition_thirds", ["composition"], "Balance focal weight using thirds, diagonals, rhythm, and breathing room."),
    ("Value Scales", "shading_sphere", ["value_control", "shading"], "Mix and shade nine distinct values from pure white to rich black."),
    ("Texture", "shading_sphere", ["texture", "observation"], "Translate matte, glossy, rough, furry, and weathered surfaces convincingly."),
    ("Gesture Drawing", "gesture_figure", ["observation", "line_control"], "Capture motion, weight, and line of action in 30–120 second studies."),
    ("Human Anatomy", "gesture_figure", ["proportion", "realism"], "Map skeletal landmarks, ribcage, pelvis, and major muscle masses."),
    ("Colour Theory", "color_wheel", ["colour_theory"], "Master hue, saturation, temperature, value, and classic color harmonies."),
    ("Colour Mixing", "color_wheel", ["colour_theory", "observation"], "Create luminous neutrals, skin tones, and shadow mixtures cleanly."),
    ("Observation Skills", "composition_thirds", ["observation", "shape_accuracy"], "Train objective seeing by overriding symbolic memory habits."),
    ("Spatial Awareness", "perspective_grid", ["perspective", "composition"], "Judge overlapping planes, scale shifts, and depth relationships."),
    ("Negative Space", "composition_thirds", ["observation", "shape_accuracy"], "Draw the silent shapes between objects to lock proportion fast."),
    ("Edges and Transitions", "shading_sphere", ["blending", "shading"], "Orchestrate hard, firm, soft, and lost edges to guide viewer focus."),
]


PORTRAIT_TOPICS = [
    ("Facial Proportions", "loomis_head", ["proportion", "observation"]),
    ("Loomis Method", "loomis_head", ["proportion", "shape_accuracy"]),
    ("Freehand Portrait Drawing", "loomis_head", ["observation", "proportion"]),
    ("Face Construction", "loomis_head", ["shape_accuracy", "perspective"]),
    ("Head Angles", "loomis_head", ["perspective", "proportion"]),
    ("Front View Portrait", "loomis_head", ["proportion", "observation"]),
    ("Side View (Profile) Portrait", "loomis_head", ["shape_accuracy", "proportion"]),
    ("Three-Quarter View Portrait", "loomis_head", ["perspective", "realism"]),
    ("Eye Construction", "eye_anatomy", ["shape_accuracy", "realism"]),
    ("Nose Construction", "forms_3d", ["shape_accuracy", "shading"]),
    ("Lip Construction", "shading_sphere", ["shading", "blending"]),
    ("Ear Construction", "forms_3d", ["observation", "shape_accuracy"]),
    ("Hair Structure & Flow", "line_control", ["texture", "value_control"]),
    ("Facial Expressions", "eye_anatomy", ["creativity", "observation"]),
    ("Skin Texture & Pores", "shading_sphere", ["texture", "realism"]),
    ("Portrait Light and Shadow", "shading_sphere", ["shading", "value_control"]),
    ("Realistic Portrait Shading", "shading_sphere", ["blending", "shading"]),
    ("Portrait Composition", "composition_thirds", ["composition", "creativity"]),
    ("Hyperrealistic Portrait Capstone", "loomis_head", ["realism", "texture", "value_control"]),
]


SPECIALIZED_COURSES = [
    ("Realistic Portrait Drawing", "loomis_head", "Capture authentic likeness, planes, and luminous skin values."),
    ("Hyperrealism", "shading_sphere", "Master photographic precision, micro-textures, and edge transitions."),
    ("Human Anatomy", "gesture_figure", "Learn skeletal armatures, muscle groups, and functional movement."),
    ("Figure Drawing", "gesture_figure", "Build dynamic poses from quick gestures to sustained life studies."),
    ("Facial Anatomy", "loomis_head", "Understand skull structure, fat pads, and expressions beneath the skin."),
    ("Eye Drawing", "eye_anatomy", ["Dedicated mastery of iris depth, eyelids, catchlights, and lashes."][0]),
    ("Nose Drawing", "forms_3d", "Construct nostrils, bridge planes, and soft transitions in every angle."),
    ("Lip Drawing", "shading_sphere", "Model the pillow forms, Cupid's bow, and subtle specular sheen."),
    ("Ear Drawing", "forms_3d", "Simplify the helix, antihelix, tragus, and shadow cavities cleanly."),
    ("Hair Drawing", "line_control", "Think in flowing ribbons, light bands, and crisp stray highlights."),
    ("Landscape Art", "composition_thirds", "Convey atmospheric depth, foliage masses, skies, and water."),
    ("Still Life Drawing", "shading_sphere", "Perfect observation, material contrast, glass, metal, and drapery."),
    ("Animal Drawing", "gesture_figure", "Construct quadruped anatomy, skeletons, movement, and character."),
    ("Wildlife Art", "composition_thirds", "Render fur, feathers, eyes, and dramatic natural habitats."),
    ("Botanical Illustration", "mandala_grid", "Achieve scientific accuracy, luminous petals, and delicate veins."),
    ("Architectural Drawing", "perspective_grid", "Master measured perspective, line weights, and spatial drama."),
    ("Fashion Illustration", "gesture_figure", "Draw elongated 9-head croquis, garment drape, and fabric sheen."),
    ("Abstract Art", "composition_thirds", "Explore gesture, color emotion, balance, and non-objective rhythm."),
    ("Classical Art", "shading_sphere", "Train with Atelier cast drawing, sight-size, and Old Master glazing."),
    ("Contemporary Art", "digital_layers", "Bridge conceptual thinking, mixed media, and bold personal voice."),
    ("Perspective Mastery", "perspective_grid", "Conquer curvilinear, inclined planes, reflections, and cast shadows."),
    ("Composition Mastery", "composition_thirds", "Direct viewer attention with Notan, thirds, diagonals, and harmony."),
]


def _make_lesson_payload(title: str, subject: str, tools: list, level_num: int, skills: list, desc: str = ""):
    lvl_label = f"Level {level_num} – {LEVEL_DEFS[level_num-1][1]}"
    return {
        "difficulty_level": lvl_label,
        "estimated_minutes": 25 + level_num * 8,
        "learning_objectives": [
            f"Apply core principles of {title} cleanly in {subject}.",
            "Maintain intentional value separation and edge control throughout the study.",
            "Evaluate proportions objectively and identify your own corrective steps.",
        ],
        "materials_required": tools[:5] if tools else ["Sketchbook", "Graphite pencils", "Kneaded eraser"],
        "step_by_step": [
            {"step": 1, "title": "Workspace & Warm-Up", "detail": f"Prepare your surface and execute 3 minutes of loose shoulder warm-up marks with {tools[0] if tools else 'your primary tool'}."},
            {"step": 2, "title": "Light Structural Block-In", "detail": f"Establish primary bounding angles, centerline, and largest negative shapes for {title} using minimal pressure."},
            {"step": 3, "title": "Separate Light & Shadow Families", "detail": "Group every shadow plane into a single unified mid-dark mass before refining any small textures."},
            {"step": 4, "title": "Model Forms & Refine Edges", "detail": "Deepen core shadows and contact occlusion; vary hard focal edges against softer receding transitions."},
            {"step": 5, "title": "Mirror Check & Polish", "detail": "Step back 2 meters or flip horizontally to catch skew, adjust contrast hierarchy, and sign the finished study."},
        ],
        "technique_explanation": (
            desc or f"In {title}, technical confidence comes from working systematically from broad structural relationships to fine surface nuance. "
            f"Resist the urge to jump into micro-detail before your proportions, angles, and two-value light/shadow map hold together from across the room."
        ),
        "common_mistakes": [
            "Pressing too heavily during the initial block-in, making proportional corrections difficult.",
            "Focusing on isolated outlines or details before establishing big masses and negative spaces.",
            "Making shadows too pale or uniform, collapsing the illusion of three-dimensional depth.",
        ],
        "how_to_correct": [
            "Hold the tool further back along the shaft for light, sweeping exploratory construction lines.",
            "Squint at your subject to merge minor details into simple dark and light shapes.",
            "Compare every shadow value directly against your darkest occlusion accent and lightest paper white.",
        ],
        "professional_tips": [
            "Keep a scrap strip beside your paper to test mark pressure, tone, or wetness before committing.",
            "Rotate or step away every 15 minutes; fresh eyes spot subtle proportion drift instantly.",
            "Save dated versions of every study in your ARTVERSE Portfolio so progress stays measurable.",
        ],
        "practice_exercises": [
            f"Warm-up drill: complete 5 rapid 2-minute thumbnail studies exploring {title}.",
            "Controlled gradient drill: render a smooth 5-value transition swatch using your primary tool.",
            f"Focused study: spend 20 minutes executing a clean finished observation of {title}.",
        ],
        "homework_assignment": {
            "title": f"Studio Assignment: {title}",
            "brief": f"Produce one clean, dated artwork applying the step-by-step workflow of '{title}' in {subject}. Upload a clear daylight photo or Practice Studio export for assessment.",
            "criteria": ["Accurate proportions & placement", "Clear separation of light and shadow", "Intentional mark-making & edge variety"],
            "minutes": 35 + level_num * 5,
        },
        "assessment_questions": [
            {
                "q": f"Which stage should come FIRST when beginning a study of {title}?",
                "options": [
                    "Fine surface texture and highlights",
                    "Light structural block-in of major shapes and angles",
                    "Darkest final accents and heavy outlines",
                    "Signing and framing",
                ],
                "answer_index": 1,
                "explanation": "Locking primary shapes and proportions early prevents painful revisions later.",
            },
            {
                "q": "Why do instructors recommend squinting while checking values?",
                "options": [
                    "It makes small textures look sharper",
                    "It simplifies confusing detail into clear light and shadow masses",
                    "It changes the color temperature",
                    "It speeds up drying time",
                ],
                "answer_index": 1,
                "explanation": "Squinting filters out minor noise so you can judge true tonal grouping instantly.",
            },
            {
                "q": "Which habit most reliably reveals subtle proportion or tilt errors?",
                "options": [
                    "Zooming closer to the smallest corner",
                    "Stepping back or viewing the artwork horizontally flipped",
                    "Pressing harder with a darker pencil",
                    "Adding more background hatching",
                ],
                "answer_index": 1,
                "explanation": "Distance and mirroring break visual adaptation so structural errors jump out.",
            },
        ],
        "primary_skills": skills,
    }


class Command(BaseCommand):
    help = "Idempotently seed ARTVERSE Academy with all mediums, fundamentals, portrait academy, specialized courses, challenges, materials, art history, and achievements."

    def handle(self, *args, **options):
        self.stdout.write("Seeding ARTVERSE Academy database...")

        # 1. Admin Account (never fabricates student progress!)
        admin_user, created = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@artverse.academy", "is_staff": True, "is_superuser": True, "first_name": "Academy Director"},
        )
        if created:
            admin_user.set_password("artverse-admin")
            admin_user.save()
        prof, _ = models.StudentProfile.objects.get_or_create(user=admin_user)
        prof.role = "admin"
        prof.display_name = "Academy Director"
        prof.save()

        # 2. Categories
        cat_map = {}
        for slug, name, desc, section, order in CATEGORIES:
            cat, _ = models.ArtCategory.objects.update_or_create(
                slug=slug,
                defaults={"name": name, "description": desc, "section": section, "order": order},
            )
            cat_map[slug] = cat

        # 3. All 68 Mediums + 7-level Course per Medium
        medium_count = 0
        for cat_slug, items in MEDIUMS_DATA.items():
            cat = cat_map[cat_slug]
            for idx, (m_name, plate_key, tools) in enumerate(items, start=1):
                m_slug = slugify(m_name)
                med, _ = models.ArtMedium.objects.update_or_create(
                    slug=m_slug,
                    defaults={
                        "name": m_name,
                        "category": cat,
                        "summary": f"Complete seven-level studio curriculum for {m_name}, progressing from foundational tool handling to exhibition-ready professional mastery.",
                        "history_note": f"{m_name} represents a vital pillar within {cat.name}, prized by artists worldwide for its distinct tactile response and expressive range.",
                        "starter_tools": tools,
                        "plate_key": plate_key,
                        "order": idx,
                    },
                )
                medium_count += 1

                # Create dedicated course for every medium if missing
                c_slug = f"course-{m_slug}"
                course, _ = models.Course.objects.get_or_create(
                    slug=c_slug,
                    defaults={
                        "title": m_name,
                        "subtitle": f"From Absolute Beginner to Professional Mastery in {m_name}",
                        "course_type": "medium",
                        "category": cat,
                        "medium": med,
                        "description": f"Structured seven-level university course covering tools, control drills, core fundamentals, complete studies, complex realism, and original portfolio development in {m_name}.",
                        "outcomes": [
                            f"Handle all core tools and surfaces for {m_name} with confidence",
                            "Apply line, proportion, value, composition, and edge control deliberately",
                            "Build a cohesive portfolio culminating in Level 7 original mastery works",
                        ],
                        "plate_key": plate_key,
                        "estimated_hours": 42,
                        "is_featured": m_slug in ("graphite-pencil-drawing", "charcoal-drawing", "watercolor-painting", "digital-illustration"),
                        "order": medium_count + 10,
                    },
                )
                if course.levels.count() == 0:
                    g_order = 1
                    for lvl_num, lvl_title, lvl_sum in LEVEL_DEFS:
                        lvl = models.CourseLevel.objects.create(
                            course=course,
                            level_number=lvl_num,
                            title=lvl_title,
                            summary=lvl_sum,
                            focus_outcome=f"Demonstrate confident {lvl_title.lower()} command in {m_name}.",
                            final_project_title=f"{m_name} — Level {lvl_num} Project",
                            final_project_brief=f"Create a finished piece demonstrating {lvl_title} competencies using {m_name}.",
                        )
                        mod = models.Module.objects.create(level=lvl, title=f"Module {lvl_num}.1: {lvl_title} Studio", description=lvl_sum, order=1)
                        # Flagship mediums get 2 lessons per level; others get 1 rich lesson per level so every level is populated and interactive!
                        lesson_titles = [f"{m_name}: {lvl_title} Core Study"]
                        if m_slug in ("graphite-pencil-drawing", "charcoal-drawing", "watercolor-painting", "oil-painting", "digital-illustration"):
                            lesson_titles.append(f"{m_name}: {lvl_title} Applied Exercise")
                        for oi, lt in enumerate(lesson_titles, start=1):
                            skills = ["line_control", "observation"] if lvl_num <= 2 else (["proportion", "value_control", "shading"] if lvl_num <= 4 else ["composition", "realism", "creativity"])
                            if "colour" in m_name.lower() or "color" in m_name.lower() or "paint" in m_name.lower() or "pastel" in m_name.lower():
                                skills = list(dict.fromkeys(skills + ["colour_theory"]))
                            payload = _make_lesson_payload(lt, m_name, tools, lvl_num, skills)
                            models.Lesson.objects.create(
                                module=mod,
                                course=course,
                                order_in_module=oi,
                                global_order=g_order,
                                slug=slugify(f"{lt}-{g_order}"),
                                title=lt,
                                reference_plate_key=plate_key,
                                demo_plate_key="shading_sphere" if lvl_num in (3, 4) else plate_key,
                                is_project=(oi == len(lesson_titles) and lvl_num >= 4),
                                **payload,
                            )
                            g_order += 1

        # 4. Complete Art Fundamentals Course (ALL 24 topics!)
        fund_course, _ = models.Course.objects.update_or_create(
            slug="complete-art-fundamentals",
            defaults={
                "title": "Complete Art Fundamentals",
                "subtitle": "All 24 Essential Visual Art Principles — Zero Experience Required",
                "course_type": "foundation",
                "category": cat_map["fundamentals"],
                "description": "The essential foundation curriculum required before mastering any medium. Covers line control, 3D forms, light & shadow, 1/2/3-point perspective, proportions, composition, value scales, texture, gesture, anatomy, colour theory, observation, negative space, and edges.",
                "outcomes": [
                    "Draw accurate shapes, 3D forms, and perspective spaces freehand",
                    "Design compelling compositions and readable value structures",
                    "Apply universal fundamentals seamlessly across drawing, painting, and digital art",
                ],
                "plate_key": "shading_sphere",
                "estimated_hours": 60,
                "is_featured": True,
                "order": 1,
            },
        )
        if fund_course.levels.count() == 0:
            lvl_objs = {}
            for lvl_num, lvl_title, lvl_sum in LEVEL_DEFS:
                lvl = models.CourseLevel.objects.create(
                    course=fund_course, level_number=lvl_num, title=lvl_title, summary=lvl_sum,
                    final_project_title=f"Fundamentals Level {lvl_num} Integration Study",
                    final_project_brief="Combine every concept from this level into one cohesive sketchbook plate.",
                )
                lvl_objs[lvl_num] = models.Module.objects.create(level=lvl, title=f"Level {lvl_num}: {lvl_title}", description=lvl_sum, order=1)

            for i, (t_title, t_plate, t_skills, t_desc) in enumerate(FUNDAMENTALS_TOPICS, start=1):
                lvl_num = min(7, ((i - 1) // 4) + 1)
                mod = lvl_objs[lvl_num]
                payload = _make_lesson_payload(t_title, "Visual Art Fundamentals", ["HB & 2B pencils", "Kneaded eraser", "A4 sketchbook", "Ruler"], lvl_num, t_skills, t_desc)
                models.Lesson.objects.create(
                    module=mod,
                    course=fund_course,
                    order_in_module=mod.lessons.count() + 1,
                    global_order=i,
                    slug=slugify(t_title),
                    title=t_title,
                    reference_plate_key=t_plate,
                    demo_plate_key=t_plate,
                    is_project=(i in (12, 24)),
                    **payload,
                )

        # 5. Portrait Master Academy (ALL 19 topics!)
        portrait_course, _ = models.Course.objects.update_or_create(
            slug="portrait-master-academy",
            defaults={
                "title": "Portrait Master Academy",
                "subtitle": "Loomis Construction, Features, Expressions, Skin Texture & Hyperrealism",
                "course_type": "portrait",
                "category": cat_map["portrait-academy"],
                "description": "Dedicated conservatory track covering every stage of portrait mastery: facial proportions, Loomis method, head angles (front, side, 3/4), individual feature construction, hair structure, expressions, realistic skin shading, composition, and hyperrealistic portraiture.",
                "outcomes": [
                    "Construct the human head convincingly from any angle using the Loomis method",
                    "Model eyes, nose, lips, ears, and hair as believable three-dimensional forms",
                    "Execute finished realistic and hyperrealistic portrait compositions",
                ],
                "plate_key": "loomis_head",
                "estimated_hours": 72,
                "is_featured": True,
                "order": 2,
            },
        )
        if portrait_course.levels.count() == 0:
            lvl_objs = {}
            for lvl_num, lvl_title, lvl_sum in LEVEL_DEFS:
                lvl = models.CourseLevel.objects.create(
                    course=portrait_course, level_number=lvl_num, title=lvl_title, summary=lvl_sum,
                    final_project_title=f"Portrait Level {lvl_num} Studio Piece",
                    final_project_brief="Produce a measured portrait demonstrating this level's structural and tonal goals.",
                )
                lvl_objs[lvl_num] = models.Module.objects.create(level=lvl, title=f"Level {lvl_num}: Portrait {lvl_title}", description=lvl_sum, order=1)

            for i, (t_title, t_plate, t_skills) in enumerate(PORTRAIT_TOPICS, start=1):
                lvl_num = min(7, ((i - 1) // 3) + 1)
                mod = lvl_objs[lvl_num]
                payload = _make_lesson_payload(t_title, "Portrait Mastery", ["2H, HB, 2B, 4B, 6B pencils", "Kneaded & mono-zero erasers", "Blending stump", "Bristol smooth"], lvl_num, t_skills)
                models.Lesson.objects.create(
                    module=mod,
                    course=portrait_course,
                    order_in_module=mod.lessons.count() + 1,
                    global_order=i,
                    slug=slugify(t_title),
                    title=t_title,
                    reference_plate_key=t_plate,
                    demo_plate_key="loomis_head" if i <= 8 else t_plate,
                    is_project=(i in (8, 17, 19)),
                    **payload,
                )

        # 6. ALL 22 Specialized Art Courses
        for idx, (s_title, s_plate, s_desc) in enumerate(SPECIALIZED_COURSES, start=1):
            c_slug = f"spec-{slugify(s_title)}"
            course, _ = models.Course.objects.get_or_create(
                slug=c_slug,
                defaults={
                    "title": s_title,
                    "subtitle": f"Specialized Mastery Track · Beginner to Professional",
                    "course_type": "specialized",
                    "category": cat_map["specialized-courses"],
                    "description": s_desc,
                    "outcomes": [
                        f"Understand core structural & observational theory behind {s_title}",
                        "Build from simple diagnostic drills to finished showcase pieces",
                    ],
                    "plate_key": s_plate,
                    "estimated_hours": 36,
                    "is_featured": False,
                    "order": 200 + idx,
                },
            )
            if course.levels.count() == 0:
                g_order = 1
                for lvl_num, lvl_title, lvl_sum in LEVEL_DEFS:
                    lvl = models.CourseLevel.objects.create(
                        course=course, level_number=lvl_num, title=lvl_title, summary=lvl_sum,
                        final_project_title=f"{s_title} — Level {lvl_num} Capstone",
                        final_project_brief=f"Deliver an original artwork applying Level {lvl_num} standards.",
                    )
                    mod = models.Module.objects.create(level=lvl, title=f"Module {lvl_num}.1: {lvl_title}", description=lvl_sum, order=1)
                    payload = _make_lesson_payload(f"{s_title}: {lvl_title}", s_title, ["Sketchbook", "Primary medium tools", "Reference photos"], lvl_num, ["observation", "composition", "realism"])
                    models.Lesson.objects.create(
                        module=mod, course=course, order_in_module=1, global_order=g_order,
                        slug=slugify(f"{s_title}-{lvl_num}"),
                        title=f"{s_title} — {lvl_title} Practice",
                        reference_plate_key=s_plate, demo_plate_key=s_plate,
                        is_project=(lvl_num == 7),
                        **payload,
                    )
                    g_order += 1

        # 7. Daily & Weekly Challenges
        graphite_m = models.ArtMedium.objects.filter(slug="graphite-pencil-drawing").first()
        charcoal_m = models.ArtMedium.objects.filter(slug="charcoal-drawing").first()
        watercolor_m = models.ArtMedium.objects.filter(slug="watercolor-painting").first()
        mixed_m = models.ArtMedium.objects.filter(slug="mixed-media").first()

        challenges = [
            ("ch-20-lines", "Draw 20 Different Lines", "daily", graphite_m, "Level 1 – Absolute Beginner", "line_control", 15, "Explore thick, thin, hesitant, confident, tapered, wavy, broken, and weighted lines across one sheet.", "line_control"),
            ("ch-10-forms", "Draw 10 Basic 3D Forms", "daily", graphite_m, "Level 1 – Absolute Beginner", "shape_accuracy", 25, "Rotate cubes, cylinders, cones, and spheres in perspective with centerline wrapping ellipses.", "forms_3d"),
            ("ch-sphere", "Draw a Realistic Sphere", "daily", graphite_m, "Level 2 – Basic Skills", "shading", 30, "Model highlight, halftone, core shadow, reflected bounce light, and crisp cast occlusion edge.", "shading_sphere"),
            ("ch-shading-grad", "Practice Shading Gradients", "daily", graphite_m, "Level 2 – Basic Skills", "value_control", 20, "Create three smooth 9-step value bars using hatching, cross-hatching, and seamless layering.", "shading_sphere"),
            ("ch-one-eye", "Draw One Realistic Eye", "daily", graphite_m, "Level 3 – Foundation", "observation", 35, "Construct eyelids wrapping the eyeball sphere, shade the sclera, and preserve crisp catchlights.", "eye_anatomy"),
            ("ch-neg-space", "Negative Space Chair Study", "daily", graphite_m, "Level 2 – Basic Skills", "observation", 25, "Ignore the object and draw only the empty air shapes framed between its legs and bars.", "composition_thirds"),
            ("ch-gesture-10", "10 Quick Gesture Poses", "daily", charcoal_m, "Level 3 – Foundation", "line_control", 20, "Limit each pose to 90 seconds; capture flow and weight transfer in one energetic S-curve.", "gesture_figure"),
            ("ch-persp-room", "One-Point Perspective Room", "daily", graphite_m, "Level 3 – Foundation", "perspective", 35, "Design a clean minimalist interior anchored to one horizon line and single vanishing point.", "perspective_grid"),
            ("ch-charcoal-still", "Create a Charcoal Still Life", "weekly", charcoal_m, "Level 4 – Intermediate", "value_control", 90, "Use toned paper, subtractive kneaded eraser lifting, and dramatic chiaroscuro lighting on 3 objects.", "shading_sphere"),
            ("ch-wc-landscape", "Paint a Watercolor Landscape", "weekly", watercolor_m, "Level 4 – Intermediate", "colour_theory", 90, "Apply graded sky wash, wet-on-wet distant hills, crisp foreground darks, and atmospheric fade.", "watercolor_wash"),
            ("ch-portrait-loomis", "Draw a Three-Quarter Portrait", "weekly", graphite_m, "Level 4 – Intermediate", "proportion", 120, "Construct the head via Loomis method, map equal thirds, and resolve two clean value families.", "loomis_head"),
            ("ch-mixed-media", "Create a Mixed-Media Artwork", "weekly", mixed_m, "Level 5 – Advanced", "creativity", 120, "Layer collage papers, gesso wash, charcoal marks, and crisp opaque accents into one unified piece.", "composition_thirds"),
        ]
        for idx, (slug, title, ctype, med, diff, skill, mins, desc, plate) in enumerate(challenges, start=1):
            models.DailyChallenge.objects.update_or_create(
                slug=slug,
                defaults={
                    "title": title, "challenge_type": ctype, "medium": med, "difficulty": diff,
                    "target_skill": skill, "estimated_minutes": mins, "description": desc,
                    "instructions": ["Gather tools and warm up for 3 minutes.", "Execute light construction guides first.", "Focus intently on the target skill criteria.", "Upload a clean photo to log streak progress."],
                    "tips": ["Work comfortably within the suggested timer.", "Don't chase perfection—chase sharp observation."],
                    "plate_key": plate, "rotation_order": idx,
                },
            )

        # 8. Achievements (all 11 required!)
        achievements = [
            ("first_artwork", "First Artwork", "Save or upload your very first artwork to your personal portfolio.", "Portfolio", "image", "1 artwork"),
            ("first_lesson", "First Completed Lesson", "Finish your first structured lesson inside the academy.", "Learning", "book", "1 lesson"),
            ("first_course", "First Completed Course", "Complete every lesson in any full academy course.", "Mastery", "award", "100% course"),
            ("streak_7", "Seven-Day Practice Streak", "Practice, study, draw, or journal for 7 consecutive days.", "Consistency", "flame", "7-day streak"),
            ("streak_30", "Thirty-Day Practice Streak", "Maintain daily studio discipline for a full 30-day streak.", "Consistency", "sun", "30-day streak"),
            ("first_portrait", "First Realistic Portrait", "Upload or create your first portrait study in the portfolio.", "Portrait", "user", "1 portrait"),
            ("first_charcoal", "First Charcoal Artwork", "Complete and archive your first charcoal medium study.", "Medium", "feather", "1 charcoal work"),
            ("first_watercolor", "First Watercolor Painting", "Archive your first watercolor painting in your portfolio.", "Medium", "droplet", "1 watercolor"),
            ("first_pro_project", "First Professional Project", "Finish a Level 6/7 or professional-tagged capstone artwork.", "Mastery", "star", "1 capstone"),
            ("advanced_skill", "Advanced Skill Completion", "Reach 80% or higher on any tracked skill assessment.", "Skills", "target", "80%+ skill"),
            ("portfolio_complete", "Portfolio Completion", "Curate 10+ artworks spanning at least 3 distinct mediums.", "Portfolio", "layers", "10 works / 3 mediums"),
        ]
        for idx, (key, title, desc, cat, icon, crit) in enumerate(achievements, start=1):
            models.Achievement.objects.update_or_create(
                key=key,
                defaults={"title": title, "description": desc, "category": cat, "icon": icon, "criteria_label": crit, "order": idx},
            )

        # 9. Materials & Tools Guide
        materials = [
            ("Pencils", "Graphite Pencil Grades (2H–8B)", "Graphite pencils combine clay (hardness) and graphite (darkness). H grades hold sharp light marks; B grades lay rich velvety darks.", "Use 2H/HB for light block-in, 2B/4B for midtones, and 6B/8B for deep occlusion shadows.", "Start with an artist set of 2H, HB, 2B, 4B, and 6B (Staedtler Mars Lumograph or Faber-Castell 9000).", "Store flat in a roll or tin; sharpen slowly with a long-point blade to avoid snapping soft cores.", ["Pressing hard with 2H instead of switching to 4B", "Using dull stubby tips inside detailed eyes"], "line_control"),
            ("Charcoal", "Willow, Vine & Compressed Charcoal", "Willow/vine charcoal yields airy erasable grays; compressed charcoal delivers ultra-dense matte blacks.", "Block in big gestures with willow charcoal, wipe softly with chamois, then anchor deep shadows with compressed.", "Pick a combo pack with medium willow sticks and soft compressed pencils.", "Spray finished works lightly with workable fixative and interleave glassine sheets.", ["Overworking heavy charcoal before locking shapes", "Smearing with bare oily fingers"], "shading_sphere"),
            ("Erasers", "Kneaded, Vinyl & Precision Erasers", "Erasers are drawing tools, not merely mistake removers.", "Press and lift kneaded putty to gently pull highlights; slice vinyl erasers into crisp edges for sharp highlights.", "Own one kneaded eraser, one white vinyl block, and one 2.3mm precision click eraser.", "Stretch and fold kneaded erasers until clean; replace vinyl erasers when hardened.", ["Scrubbing hard and tearing paper tooth", "Using colored rubber erasers that stain paper"], "shading_sphere"),
            ("Blending Tools", "Tortillons, Blending Stumps & Chamois", "Smooth compressed paper tools and soft leather cloths for velvety tonal transitions.", "Lightly feather pencil grain in circular motions; dedicate separate stumps for light and dark values.", "Carry two sizes (#2 and #6) plus a small soft chamois cloth.", "Clean stumps gently on fine sandpaper rather than washing with water.", ["Smudging every inch of a drawing into flat mud", "Relying on stumps instead of even hatching control"], "shading_sphere"),
            ("Paper Types", "Cold-Press, Hot-Press & Tooth Papers", "Paper weight (gsm) and texture (tooth) profoundly shape every dry or wet mark.", "Use cold-press (300gsm) for expressive watercolor washes, hot-press/Bristol smooth for ink and hyperrealism.", "Choose 160–200gsm acid-free sketchbook for dry media and 300gsm 100% cotton for watercolor.", "Store flat in dry portfolios away from direct sunlight and humidity.", ["Painting heavy water washes on thin 100gsm paper", "Mixing wet media without taping paper edges"], "watercolor_wash"),
            ("Canvas Types", "Stretched Cotton, Linen & Wood Panels", "Rigid and flexible gesso-primed painting supports for oil and acrylic.", "Verify triple-primed acrylic gesso for acrylics/oils; fine Belgian linen excels for portrait glazing.", "Start with medium-tooth stretched cotton canvas or primed MDF panels for studies.", "Keep upright away from sharp corners; tighten loose cotton with rear corner keys.", ["Painting oils directly onto unprimed raw canvas", "Storing wet canvases stacked face-to-face"], "color_wheel"),
            ("Brushes", "Rounds, Flats, Filberts & Riggers", "Brush shape and hair spring dictate edge crispness, stroke load, and wash control.", "Load belly generously for washes; pinch damp tip on cloth to lift crisp edges or pull delicate hairs.", "Begin with synthetic/sable rounds #4/#8, flat #12, and filbert #6.", "Rinse thoroughly immediately after painting; reshape bristles and dry flat or tip-down.", ["Leaving acrylic paint drying in the metal ferrule", "Storing brushes resting upright on their bristles"], "watercolor_wash"),
            ("Pastels", "Soft, Hard & Oil Pastels", "Pure pigment sticks bound with minimal gum tragacanth (dry) or wax/oil.", "Build broad strokes with soft sticks on sanded paper; refine edges with hard/pastel pencils.", "Start with a 24-stick half-stick soft pastel landscape/portrait assortment.", "Keep finished pastel works framed behind spacers or covered with glassine.", ["Spraying heavy varnish that darkens dry pastels", "Working on overly slick copy paper"], "color_wheel"),
            ("Digital Equipment", "Graphics Tablets & Pen Displays", "Pressure-sensitive styli translate tilt and force into fluid digital brushwork.", "Calibrate pen pressure curve for comfortable mid-weight control and configure undo/brush-size shortcuts.", "A medium screenless pen tablet (Wacom Intuos / XP-Pen / Huion) is ideal and ergonomic for beginners.", "Replace worn nibs promptly and use a two-finger drawing glove to glide cleanly.", ["Painting zoomed in at 400% for hours", "Using 50+ messy unlabelled layers"], "digital_layers"),
            ("Painting Surfaces", "Watercolor Blocks, Gesso Boards & Wasli", "Specialized supports optimized for glazing, scratching, fresco, or miniature work.", "Match absorbency and flexibility to your binder (rigid panels for egg tempera and encaustic).", "Experiment with cold-press pads and primed hardboard panels before stretching custom linen.", "Label back edges with medium, date, and varnish status.", ["Ignoring acid-free archival ratings on keeper pieces", "Sanding gesso dust without ventilation"], "forms_3d"),
            ("Drawing Materials", "Dip Nibs, Fineliners & India Ink", "Archival pigment pens and flexible steel nibs for crisp line art and cross-hatching.", "Wipe new steel nibs gently before dipping; pull lines steadily without heavy lateral scraping.", "Use waterproof pigment fineliners (0.1, 0.3, 0.5) plus a brush pen for expressive weight.", "Cap pens horizontally and rinse dip nibs clean in warm water after every session.", ["Using non-waterproof ink beneath watercolor washes", "Pressing felt fineliner tips hard at flat angles"], "line_control"),
            ("Painting Materials", "Palettes, Mediums, Solvents & Varnishes", "Auxiliary chemistry governing drying time, gloss, transparency, and archival film strength.", "Follow the 'fat over lean' rule in oils; keep palettes arranged from warm to cool values.", "Glass or tear-off palettes for oils, ceramic wells for watercolor, stay-wet tray for acrylics.", "Dispose solvent-soaked rags safely in sealed metal containers; ventilate studios well.", ["Varnishing oil paintings before full 6–12 month curing", "Thinning acrylics excessively with plain water (>30%)"], "color_wheel"),
        ]
        for idx, (cat, name, desc, how, rec, maint, mistakes, plate) in enumerate(materials, start=1):
            models.MaterialGuide.objects.update_or_create(
                slug=slugify(name),
                defaults={
                    "category": cat, "name": name, "description": desc, "how_to_use": how,
                    "beginner_recommendation": rec, "maintenance": maint,
                    "common_mistakes": mistakes, "plate_key": plate, "order": idx,
                },
            )

        # 10. Art History & Artist Knowledge
        history = [
            ("movement", "Classical Art", "500 BCE – 400 CE", "Greece & Rome", "Rooted in idealized proportion, contrapposto stance, architectural harmony, and civic realism.", ["Balanced symmetry & golden ratios", "Contrapposto natural weight shift", "Sculptural clarity of drapery"], ["Parthenon Marbles", "Doryphoros by Polykleitos"], "sculpture_form"),
            ("movement", "Renaissance", "1400 – 1600", "Italy & Northern Europe", "Revived classical humanism alongside scientific anatomy, linear perspective, and oil glazing mastery.", ["Linear one/two-point perspective", "Chiaroscuro & sfumato transitions", "Accurate anatomical construction"], ["Vitruvian Man", "Sistine Chapel Ceiling", "School of Athens"], "perspective_grid"),
            ("movement", "Realism", "1840 – 1880", "France & Europe", "Rejected theatrical idealization to depict everyday laborers, candid light, and honest human presence.", ["Unembellished observation", "Direct tonal accuracy", "Contemporary working-life subjects"], ["The Gleaners", "The Stone Breakers"], "shading_sphere"),
            ("movement", "Impressionism", "1860 – 1890", "France", "Captured fleeting outdoor daylight with broken brushwork, luminous shadows, and pure color vibration.", ["En plein air immediacy", "Visible directional brushstrokes", "Optical color mixing"], ["Impression, Sunrise", "Water Lilies"], "watercolor_wash"),
            ("movement", "Expressionism", "1905 – 1930", "Germany & Europe", "Prioritized raw psychological emotion over strict optical realism through bold distortion and intense hue.", ["Energetic gestural line", "Non-local emotional palettes", "Stark tonal contrast"], ["The Scream", "Der Blaue Reiter works"], "gesture_figure"),
            ("movement", "Surrealism", "1924 – 1966", "Global / France", "Explored dream logic, subconscious symbolism, and startling juxtapositions painted with sharp precision.", ["Impossible spatial logic", "Hyper-detailed dream imagery", "Psychological narrative"], ["The Persistence of Memory", "The Son of Man"], "composition_thirds"),
            ("movement", "Cubism", "1907 – 1920", "Paris", "Deconstructed subjects into overlapping geometric planes viewed simultaneously from multiple angles.", ["Faceted planar geometry", "Compressed shallow depth", "Multiple simultaneous viewpoints"], ["Les Demoiselles d'Avignon", "Guernica"], "forms_3d"),
            ("movement", "Modern & Contemporary Art", "1900 – Present", "Global", "Expanded art into abstraction, installation, conceptual inquiry, digital worlds, and cross-cultural media.", ["Boundary-breaking materials", "Identity & cultural discourse", "Digital & interactive mediums"], ["Abstract Expressionism", "Digital Concept Installations"], "digital_layers"),
            ("artist", "Leonardo da Vinci", "1452 – 1519", "Italy", "Ultimate polymath whose anatomical notebooks, sfumato shading, and compositional pyramids redefined Western drawing.", ["Delicate sfumato edge transitions", "Relentless observational sketching", "Pyramidal compositions"], ["Mona Lisa", "The Last Supper", "Anatomical Folios"], "loomis_head"),
            ("artist", "Rembrandt van Rijn", "1606 – 1669", "Netherlands", "Master of golden chiaroscuro lighting, compassionate psychological portraiture, and expressive etching lines.", ["Warm spotlight emerging from darkness", "Rich impasto highlights", "Deeply human expressions"], ["The Night Watch", "Self-Portraits"], "shading_sphere"),
            ("artist", "Vincent van Gogh", "1853 – 1890", "Netherlands / France", "Turned rhythmic directional strokes and vibrant complementary colors into unforgettable emotional landscapes.", ["Swirling tactile impasto", "Fearless complementary contrasts", "Intimate daily drawing practice"], ["The Starry Night", "Wheatfield with Crows"], "color_wheel"),
            ("artist", "Frida Kahlo", "1907 – 1954", "Mexico", "Fused autobiographical honesty, Mexican folk iconography, and fierce psychological portraiture.", ["Symbolic personal storytelling", "Intimate direct gaze", "Bold indigenous palettes"], ["The Two Fridas", "Self-Portrait with Thorn Necklace"], "composition_thirds"),
            ("tradition", "Madhubani (Mithila) Art", "Ancient – Present", "Bihar, India", "Distinctive folk painting filled with double-outlined geometric borders, nature symbolism, and dense pattern fill.", ["Zero blank background space", "Double contour linework", "Symbolic flora, fish & peacocks"], ["Kohbar Wedding Murals", "Bharni & Kachni styles"], "mandala_grid"),
            ("tradition", "Warli Art", "2500 BCE – Present", "Maharashtra, India", "Minimalist monochrome storytelling using white rice paste triangles, circles, and lines on terracotta walls.", ["Human figures built from twin triangles", "Spiral Tarpa community dances", "Rhythmic narrative friezes"], ["Tarpa Dance Compositions", "Harvest Village Scenes"], "mandala_grid"),
            ("tradition", "Tanjore (Thanjavur) Painting", "16th C. – Present", "Tamil Nadu, India", "Classical South Indian sacred art celebrated for luminous gold foil relief, embedded stones, and rich mineral colors.", ["Raised gesso relief work", "22-karat gold leaf surfaces", "Devotional iconic symmetry"], ["Classical Temple Icons"], "composition_thirds"),
            ("tradition", "Japanese Ukiyo-e Woodblock", "1603 – 1868", "Japan", "Mastery of crisp ink contour, flat graphic color shapes, asymmetrical framing, and carved woodblock precision.", ["Dramatic cropped compositions", "Carved calligraphic outlines", "Subtle bokashi color fades"], ["The Great Wave off Kanagawa"], "line_control"),
        ]
        for idx, (etype, title, period, region, summary, chars, works, plate) in enumerate(history, start=1):
            models.ArtHistoryEntry.objects.update_or_create(
                slug=slugify(title),
                defaults={
                    "entry_type": etype, "title": title, "period": period, "region": region,
                    "summary": summary, "educational_notes": f"Study {title} by recreating a simplified value thumbnail focusing on its defining characteristics.",
                    "key_characteristics": chars, "notable_works": works, "plate_key": plate, "order": idx,
                },
            )

        self.stdout.write(self.style.SUCCESS(
            f"ARTVERSE seeded cleanly! Mediums={models.ArtMedium.objects.count()}, "
            f"Courses={models.Course.objects.count()}, Lessons={models.Lesson.objects.count()}, "
            f"Materials={models.MaterialGuide.objects.count()}, History={models.ArtHistoryEntry.objects.count()}, "
            f"Challenges={models.DailyChallenge.objects.count()}, Achievements={models.Achievement.objects.count()}"
        ))
