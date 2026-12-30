from django.core.management.base import BaseCommand
from academy import models


# Real Tamil art tutorial channel suggestions discovered via web search (no unverified video IDs!)
TAMIL_CHANNEL_HINTS = {
    "graphite": ("Srithar Artist / Helaela / Colors of Bumblebee", "pencil drawing shading basics for beginners in tamil"),
    "charcoal": ("Srithar Artist / Chandru Drawing Class", "charcoal drawing portrait shading tutorial in tamil"),
    "portrait": ("Suan Arts / Dreamy Art Tamil / Sketch Something", "loomis method realistic portrait drawing in tamil"),
    "eye": ("Suan Arts / Sketch Something", "realistic eye drawing step by step tutorial in tamil"),
    "nose": ("Suan Arts / Dreamy Art Tamil", "realistic nose drawing tutorial in tamil"),
    "lip": ("Suan Arts / Dreamy Art Tamil", "realistic lips drawing tutorial in tamil"),
    "ear": ("Dreamy Art Tamil / Sketch Something", "realistic ear drawing tutorial in tamil"),
    "hair": ("Sketch Something / Colors of Bumblebee", "realistic hair drawing pencil shading in tamil"),
    "watercolor": ("Sketch Something / Lara Art Unlimited / Prema Watercolor", "watercolor painting basics for beginners in tamil"),
    "gouache": ("Prema Watercolor / Lara Art Unlimited", "gouache painting basics tutorial in tamil"),
    "acrylic": ("Lara Art Unlimited / Chithiram Drawing Studio", "acrylic painting tutorial for beginners in tamil"),
    "oil": ("Chithiram Drawing Studio / Sketch Something", "oil painting basics tutorial in tamil"),
    "mandala": ("Colors of Bumblebee / Tamil Art Craft", "mandala art drawing for beginners in tamil"),
    "calligraphy": ("Tamil Calligraphy / Hand Lettering Tamil", "calligraphy brush pen basics tutorial in tamil"),
    "perspective": ("Helaela / Srithar Artist", "one point two point perspective drawing in tamil"),
    "anatomy": ("Suan Arts / Helaela", "human anatomy figure drawing tutorial in tamil"),
    "gesture": ("Helaela / Suan Arts", "gesture drawing basics tutorial in tamil"),
    "digital": ("Tamil Digital Art / Concept Art Tamil", "digital painting illustration tutorial for beginners in tamil"),
    "anime": ("Anime Drawing Tamil / Manga Tamil", "anime manga face drawing tutorial in tamil"),
    "manga": ("Anime Drawing Tamil / Manga Tamil", "manga drawing basics tutorial in tamil"),
    "landscape": ("Lara Art Unlimited / Prema Watercolor", "landscape drawing painting tutorial in tamil"),
    "botanical": ("Prema Watercolor / Chithiram Drawing Studio", "botanical flower illustration tutorial in tamil"),
    "sculpture": ("Tamil Clay Modelling / Craft Studio", "clay modelling sculpture basics tutorial in tamil"),
    "madhubani": ("Indian Folk Art Tamil", "madhubani folk art painting tutorial in tamil"),
    "warli": ("Indian Folk Art Tamil", "warli art easy drawing tutorial in tamil"),
    "tanjore": ("Tanjore Painting Tamil", "tanjore painting step by step tutorial in tamil"),
    "rangoli": ("Tamil Kolam & Rangoli", "rangoli kolam design tutorial in tamil"),
}


def _video_meta(title: str, subject: str, is_course: bool = False):
    hay = f"{title} {subject}".lower()
    channels = "Srithar Artist / Sketch Something / Chithiram Drawing Studio"
    base_query = f"{title} drawing art tutorial in tamil"
    for key, (ch, q) in TAMIL_CHANNEL_HINTS.items():
        if key in hay:
            channels = ch
            base_query = q if is_course else f"{title} {q}"
            break
    label = "Course Overview" if is_course else "Lesson Tutorial"
    return {
        "tamil_video_title": f"{title} — தமிழ் {label} ({channels})",
        "tamil_video_description": (
            f"இந்தப் பாடத்தைத் தொடங்குவதற்கு முன் {title} பற்றிய தமிழ் வழிகாட்டுதல் வீடியோவைப் பாருங்கள். "
            f"பரிந்துரைக்கப்படும் தமிழ் YouTube சேனல்கள்: {channels}. "
            "Admin நேரடியாக சரிபார்க்கப்பட்ட YouTube வீடியோ URL-ஐச் சேர்த்தவுடன் இங்கேயே embed playback இயங்கும்."
        ),
        "tamil_video_search_query": base_query[:210],
    }


def _tier_from_course(course):
    if course.course_type == "foundation":
        return "Beginner"
    if course.course_type == "portrait":
        return "Intermediate"
    if "hyperrealism" in course.slug or "contemporary" in course.slug:
        return "Advanced"
    return "Beginner to Advanced"


def _build_steps_for_lesson(lesson):
    """Creates 5 structured, bite-sized Tamil + English LessonStep definitions from an existing Lesson."""
    title = lesson.title
    materials = lesson.materials_required or ["Sketchbook", "Pencil", "Eraser"]
    objs = lesson.learning_objectives or [f"Understand {title}"]
    steps_raw = lesson.step_by_step or []
    mistakes = lesson.common_mistakes or ["Drawing too darkly at the start", "Skipping big shapes and proportions"]
    fixes = lesson.how_to_correct or ["Use light pressure for block-in", "Squint to check light vs shadow masses"]
    tips = lesson.professional_tips or ["Step back frequently to verify balance and proportions."]
    exercises = lesson.practice_exercises or [f"Practice a focused 15-minute study on {title}."]
    hw = lesson.homework_assignment or {}
    skill_words = [models.SKILL_LABELS.get(k, k) for k in (lesson.primary_skills or [])]
    terms_list = list(dict.fromkeys(skill_words + ["Proportion", "Light & Shadow", "Edge Control", "Observation"]))[:5]
    keywords_core = list(dict.fromkeys([w.lower() for w in skill_words] + ["light", "shadow", "shape", "proportion", "line", "value"]))[:5]

    practice_lines = "\n".join(
        f"• படி {s.get('step', idx+1)} ({s.get('title', 'Step')}): {s.get('detail', '')}"
        for idx, s in enumerate(steps_raw[:5])
    ) or f"• அடிப்படை வடிவங்களை மெல்லிய கோடுகளுடன் வரைந்து {title} பயிற்சியை முழுமைப்படுத்தவும்."

    return [
        {
            "step_order": 1,
            "title": "அறிமுகம் & தேவையான பொருட்கள் (Introduction & Materials)",
            "explanation_ta": (
                f"இந்தப் பாடத்தில் நாம் '{title}' பற்றி படிப்படியாகக் கற்றுக்கொள்ளப் போகிறோம். "
                f"முதலில் மேலே உள்ள தமிழ் YouTube வழிகாட்டி வீடியோவைக் கவனமாகப் பாருங்கள். "
                f"பின்பு கீழே பட்டியலிடப்பட்டுள்ள பொருட்களை உங்கள் மேசையில் தயாராக வைத்துக்கொள்ளுங்கள்.\n\n"
                f"முக்கியக் குறிக்கோள்: {objs[0]}"
            ),
            "english_terms": [{"term": m, "note": "Required tool/material"} for m in materials[:5]],
            "plate_key": lesson.reference_plate_key or "graphite_basics",
            "practical_example": f"பயிற்சியைத் தொடங்கும் முன் ஒரு சிறிய scrap paper-ல் {materials[0]} அழுத்தத்தை (pressure) 30 விநாடி சோதித்துப் பாருங்கள்.",
            "key_points": [
                f"தேவையான பொருட்கள்: {', '.join(materials[:5])}.",
                "நல்ல வெளிச்சம் (daylight or soft desk lamp) இருக்கும் இடத்தில் உட்காருங்கள்.",
                "முழுப் படத்தையும் அவசரமாக முடிக்காமல் ஒரு படி ஒரு படியாகப் பயிற்சி செய்யுங்கள்.",
            ],
            "common_mistakes": [
                "சரியான காகிதம் அல்லது பென்சில் இல்லாமல் பயிற்சியைத் தொடங்குவது.",
                "தமிழ் வீடியோவைப் பார்க்காமல் நேரடியாகக் கடினமான detail-க்குத் தாவுவது.",
            ],
            "next_action": "பொருட்கள் தயாரானதும் கீழே 'Mark Step Complete & Unlock Next' பொத்தானை அழுத்தி Step 2-க்குச் செல்லுங்கள்.",
            "requires_task": False,
        },
        {
            "step_order": 2,
            "title": "அடிப்படைக் கோட்பாடு & நுட்பம் (Core Concept & Technique)",
            "explanation_ta": (
                f"'{title}' பாடத்தின் மையக் கோட்பாடு இதுதான்: முதலில் பெரிய வடிவங்கள் (big shapes), "
                "அளவுகள் (proportions), மற்றும் ஒளி-நிழல் பிரிவு (light and shadow family) ஆகியவற்றை உறுதி செய்த பின்புதான் "
                "சிறிய நுணுக்கங்களை (details) சேர்க்க வேண்டும்.\n\n"
                f"தொழில்நுட்ப விளக்கம்: {lesson.technique_explanation}"
            ),
            "english_terms": [{"term": t, "note": "Key technical term"} for t in terms_list],
            "plate_key": lesson.demo_plate_key or lesson.reference_plate_key or "shading_sphere",
            "practical_example": (
                f"உதாரணம்: {title} வரையும்போது, உங்கள் கண்களைச் சிறிது சுருக்கி (squint) பாருங்கள். "
                "அப்போது சிறிய கோடுகள் மறைந்து, எது வெளிச்சமான பகுதி (light mass), எது நிழலான பகுதி (shadow mass) என்பது தெளிவாகத் தெரியும்."
            ),
            "key_points": tips[:3],
            "common_mistakes": mistakes[:2],
            "next_action": "கோட்பாட்டைப் புரிந்துகொண்ட பிறகு Step 3-ல் உள்ள நடைமுறைப் பயிற்சியை (practical task) செய்யத் தயாராகுங்கள்.",
            "requires_task": False,
        },
        {
            "step_order": 3,
            "title": "படிப்படியான செயல்முறைப் பயிற்சி (Guided Practice Task)",
            "explanation_ta": (
                f"இப்போது உங்கள் கையால் '{title}' பயிற்சியைச் செய்து பாருங்கள். கீழே உள்ள படிகளை வரிசையாகப் பின்பற்றுங்கள்:\n"
                f"{practice_lines}\n\n"
                f"பயிற்சித் திட்டம்: {exercises[0]}"
            ),
            "english_terms": [{"term": "Block-in", "note": "ஆரம்ப மெல்லிய அமைப்பு"}, {"term": "Value Grouping", "note": "ஒளி-நிழல் பிரிவு"}, {"term": "Observation", "note": "கூர்மையான கவனிப்பு"}],
            "plate_key": lesson.demo_plate_key or "shading_sphere",
            "practical_example": "முதல் 5 நிமிடத்திற்கு மெல்லிய கோடுகளில் (light strokes) மட்டுமே அமைப்பைப் போட்டுக்கொள்ளுங்கள். தவறு இருந்தால் எளிதாகத் திருத்த முடியும்.",
            "key_points": [
                "ஒவ்வொரு கோட்டையும் தோள்பட்டையிலிருந்து (shoulder) தன்னம்பிக்கையோடு இழுங்கள்.",
                "முக்கிய அளவுகளைப் (proportions) புள்ளிகளாகக் குறித்துக்கொள்ளுங்கள்.",
                "பயிற்சி முடிந்ததும் ஒரு தெளிவான போட்டோ அல்லது Practice Studio screenshot எடுத்துச் சமர்ப்பிக்கவும்.",
            ],
            "common_mistakes": mistakes[:3],
            "next_action": "கீழே உள்ள Submission பெட்டியில் நீங்கள் கற்றுக்கொண்டதை 2–4 வரிகளில் எழுதி (படமும்/screenshot-ம் இணைக்கலாம்) Submit செய்யுங்கள். AI மதிப்பீடு தேர்ச்சி பெற்றதும் Step 4 திறக்கும்.",
            "requires_task": True,
            "task_title": f"பயிற்சி 1: {title} — Practice Log & Sketch",
            "task_prompt": (
                f"1) '{title}' பாடத்தில் நீங்கள் பயிற்சி செய்த செயல்முறையைத் தமிழ் அல்லது ஆங்கிலத்தில் 2–4 வரிகளில் விளக்குங்கள் "
                f"(கட்டாயமாகத் தொட்டுப் பேச வேண்டிய கருத்துகள்: {', '.join(terms_list[:3])}). "
                "2) விருப்பம்/பரிந்துரை: உங்கள் பயிற்சிப் படத்தின் photo/screenshot அல்லது PDF குறிப்பைப் பதிவேற்றுங்கள்."
            ),
            "task_type": "mixed",
            "expected_keywords": keywords_core,
            "min_answer_chars": 30,
        },
        {
            "step_order": 4,
            "title": "தவறுகளைக் கண்டறிந்து திருத்துதல் (Common Mistakes & Corrections)",
            "explanation_ta": (
                "ஒரு சிறந்த கலைஞர் தன் தவறுகளைத் தானே கவனித்துத் திருத்திக்கொள்வார். "
                f"'{title}' பயிற்சியில் பல மாணவர்கள் செய்யும் பொதுவான தவறுகளையும், அவற்றைச் சரிசெய்யும் எளிய வழிகளையும் கீழே ஒப்பிட்டுப் பாருங்கள்.\n\n"
                "உங்கள் படத்தைக் கண்ணாடியில் (mirror flip) அல்லது 2 மீட்டர் தூரத்தில் வைத்துப் பாருங்கள் — கோணப் பிழைகள் உடனே தெரியும்!"
            ),
            "english_terms": [{"term": "Mirror Check", "note": "கண்ணாடி / flip சோதனை"}, {"term": "Negative Space", "note": "இடைவெளி வடிவங்கள்"}, {"term": "Core Shadow", "note": "ஆழமான நிழல் கோடு"}],
            "plate_key": lesson.reference_plate_key or "shading_sphere",
            "practical_example": "சரிசெய்யும் முறை: " + " | ".join(fixes[:3]),
            "key_points": fixes[:3],
            "common_mistakes": mistakes[:3],
            "next_action": "உங்கள் பயிற்சியில் உள்ள ஒரு தவறைத் திருத்திவிட்டு Step 5-ல் இறுதிச் சமர்ப்பிப்புக்குச் செல்லுங்கள்.",
            "requires_task": False,
        },
        {
            "step_order": 5,
            "title": "இறுதிப் பயிற்சி சமர்ப்பிப்பு & மதிப்பீடு (Final Assignment Submission)",
            "explanation_ta": (
                f"வாழ்த்துகள்! இப்போது '{title}' பாடத்தின் இறுதிப் படிக்கு வந்துவிட்டீர்கள். "
                f"கீழே உள்ள வீட்டுப்பாடத்தை (homework assignment) முழுமையாகச் செய்து சமர்ப்பியுங்கள்.\n\n"
                f"Assignment: {hw.get('brief', f'Complete one clean finished study applying {title}.')}"
            ),
            "english_terms": [{"term": "Finished Study", "note": "முழுமையான பயிற்சிப் படம்"}, {"term": "Critique", "note": "மதிப்பீடு & கருத்து"}, {"term": "Resubmission", "note": "திருத்தி மீண்டும் அனுப்புதல்"}],
            "plate_key": lesson.demo_plate_key or "composition_thirds",
            "practical_example": "நீங்கள் சமர்ப்பித்தவுடன் AI மதிப்பீடு உடனே தவறுகள், சரிசெய்யும் முறை மற்றும் மதிப்பெண் (score) தரும். தவறுகள் இருந்தால் திருத்தி மீண்டும் (resubmit) அனுப்பலாம் அல்லது Admin/Instructor manual review பெறலாம்.",
            "key_points": hw.get("criteria", ["Accurate proportions", "Clear light and shadow", "Clean presentation"]),
            "common_mistakes": [
                "மங்கலான அல்லது இருட்டான போட்டோவைச் சமர்ப்பிப்பது.",
                "சிறிய விளக்கக் குறிப்பு (reflection notes) இல்லாமல் வெறும் கோப்பை மட்டும் அனுப்புவது.",
            ],
            "next_action": "உங்கள் இறுதிப் பயிற்சிப் படம் அல்லது ஆவணத்தை விளக்கத்துடன் Submit செய்யுங்கள். 70+ மதிப்பெண் அல்லது ஆசிரியர் ஒப்புதல் கிடைத்ததும் இந்தப் பாடம் முழுமையாகும்!",
            "requires_task": True,
            "task_title": hw.get("title", f"Final Assignment: {title}"),
            "task_prompt": (
                f"உங்கள் இறுதி '{title}' பயிற்சியின் புகைப்படம்/screenshot அல்லது ஆவணத்தை (PDF/DOCX/TXT) பதிவேற்றி, "
                "என்ன கருவிகள் பயன்படுத்தினீர்கள், என்ன சவாலாக இருந்தது, எது மேம்பட்டது என்பதைத் தமிழ் அல்லது ஆங்கிலத்தில் எழுதுங்கள்."
            ),
            "task_type": "mixed",
            "expected_keywords": list(dict.fromkeys(keywords_core[:3] + ["shadow", "practice", "improve"])),
            "min_answer_chars": 35,
        },
    ]


class Command(BaseCommand):
    help = "Non-destructively upgrades all existing courses and lessons with Tamil video guidance and step-by-step interactive LessonSteps."

    def handle(self, *args, **options):
        self.stdout.write("Upgrading existing ARTVERSE courses & lessons into Step-by-Step Interactive LMS...")

        courses = models.Course.objects.all()
        c_updated = 0
        for c in courses:
            v = _video_meta(c.title, c.category.name if c.category else "", is_course=True)
            changed = False
            if not c.introduction_ta:
                c.introduction_ta = (
                    f"{c.title} — இது {c.skill_level_tier} நிலையிலான முழுமையான தமிழ் + ஆங்கிலம் வழிகாட்டுதல் பாடத்திட்டம். "
                    "ஒவ்வொரு பாடமும் சிறிய, எளிதாகப் புரியக்கூடிய படிகளாகப் (steps) பிரிக்கப்பட்டு, "
                    "தமிழ் YouTube வீடியோ வழிகாட்டல், நடைமுறைப் பயிற்சிகள் மற்றும் AI / ஆசிரியர் மதிப்பீட்டுடன் வழங்கப்படுகிறது."
                )
                changed = True
            if not c.skill_level_tier or c.skill_level_tier == "Beginner to Advanced":
                c.skill_level_tier = _tier_from_course(c)
                changed = True
            if not c.tamil_video_title:
                c.tamil_video_title = v["tamil_video_title"]
                c.tamil_video_description = v["tamil_video_description"]
                c.tamil_video_search_query = v["tamil_video_search_query"]
                changed = True
            if changed:
                c.save()
                c_updated += 1

        lessons = models.Lesson.objects.select_related("course").prefetch_related("steps").all()
        l_updated = 0
        steps_created = 0
        for l in lessons:
            changed = False
            if not l.tamil_video_title:
                v = _video_meta(l.title, l.course.title, is_course=False)
                l.tamil_video_title = v["tamil_video_title"]
                l.tamil_video_description = v["tamil_video_description"]
                l.tamil_video_search_query = v["tamil_video_search_query"]
                changed = True
            if not l.introduction_ta:
                l.introduction_ta = (
                    f"'{l.title}' பாடத்தில் அடிப்படைப் பொருட்கள் முதல் இறுதிப் பயிற்சிச் சமர்ப்பிப்பு வரை "
                    "5 எளிய படிகள் உள்ளன. ஒரு படியை முடித்த பின்புதான் அடுத்த படி திறக்கும்."
                )
                changed = True
            if changed:
                l.save()
                l_updated += 1

            # Idempotently populate 5 interactive LessonSteps only if lesson has none yet
            if l.steps.count() == 0:
                step_defs = _build_steps_for_lesson(l)
                models.LessonStep.objects.bulk_create([
                    models.LessonStep(lesson=l, **sd) for sd in step_defs
                ])
                steps_created += len(step_defs)

        self.stdout.write(self.style.SUCCESS(
            f"LMS Upgrade Complete! Courses updated={c_updated}/{courses.count()}, "
            f"Lessons updated={l_updated}/{lessons.count()}, New LessonSteps created={steps_created}, "
            f"Total LessonSteps in DB={models.LessonStep.objects.count()}"
        ))
