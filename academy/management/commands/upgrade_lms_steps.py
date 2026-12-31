from django.core.management.base import BaseCommand
from academy import models
from academy.master_curriculum import build_master_guide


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
            "title": "பொருட்களை எடுத்துக்கோங்க! (Get Ready!)",
            "explanation_ta": (
                f"ஹாய் நண்பா! 😊 இன்னைக்கு நாம '{title}' ரொம்ப ரொம்ப ஈஸியா வரையப் போறோம்!\n\n"
                "பயப்படவே வேண்டாம் — ஒரு குட்டி பாப்பா கத்துக்கிற மாதிரி மெதுவா, ஜாலியா கத்துக்கலாம்!\n\n"
                "✨ முதல்ல மேல இருக்கிற Motion Video-வ Play பண்ணிப் பாருங்க.\n"
                f"✨ அப்புறம் உங்கள் பக்கத்துல {materials[0]} எடுத்து வச்சுக்கோங்க!"
            ),
            "english_terms": [{"term": m, "note": "எடுத்து வச்சுக்க வேண்டிய பொருள்"} for m in materials[:4]],
            "plate_key": lesson.reference_plate_key or "graphite_basics",
            "practical_example": f"குட்டி விளையாட்டு 🎮: சும்மா ஒரு waste paper-ல {materials[0]} வச்சு 5 கோடு போட்டு விளையாடிப் பாருங்க!",
            "key_points": [
                f"உங்க கிட்ட {materials[0]} இருந்தா போதும் — இப்பவே தொடங்கலாம்!",
                "நல்ல வெளிச்சம் இருக்கிற இடத்துல ஜாலியா உட்காருங்க.",
                "அவசரமே இல்லை! ஒரு சின்ன ஸ்டெப் முடிச்சா போதும்! 🎉",
            ],
            "common_mistakes": [
                "வேண்டாம்: அவசரமா முழு படத்தையும் உடனே வரைய try பண்றது.",
                "வேண்டாம்: 'எனக்கு வரல'ன்னு பயப்படுறது — எல்லாரும் இப்படியேதான் ஆரம்பிப்பாங்க! 😊",
            ],
            "next_action": "பொருட்கள் ரெடியா? சூப்பர்! கீழே நீல/கருப்பு Button-ஐ அழுத்தி Step 2-க்குப் போங்க! 👉",
            "requires_task": False,
        },
        {
            "step_order": 2,
            "title": "மந்திர ரகசியம் என்ன? (Simple Secret!)",
            "explanation_ta": (
                f"இப்போ '{title}'-ஓட சின்ன மந்திர ரகசியத்தைப் பார்ப்போமா? ✨\n\n"
                "1️⃣ மேல இருக்கிற Motion Video-வ மெதுவா (0.5× Speed!) வச்சுப் பாருங்க.\n"
                "2️⃣ முதல்ல **பெரிய வடிவம்** (Circle / Box / Line) மட்டும் மெல்லிசா போடுங்க!\n"
                "3️⃣ அப்புறம் **ஒளி** (Light) எங்க வருது, **நிழல்** (Shadow) எங்க இருக்குன்னு பாருங்க!\n"
                "4️⃣ கடைசியிலதான் சின்ன **Detail** சேர்க்கணும் — அவ்வளவுதான்! ரொம்ப ஈஸி!"
            ),
            "english_terms": [{"term": t, "note": "சின்ன English பெயர்"} for t in terms_list[:4]],
            "plate_key": lesson.demo_plate_key or lesson.reference_plate_key or "shading_sphere",
            "practical_example": (
                "கண் மூடித் திறக்கிற மந்திரம் 👀: உங்க கண்ணைக் கொஞ்சம் சின்னதா சுருக்கி (squint) பாருங்க — "
                "எது வெள்ளை (Light), எது கருப்பு (Shadow)னு உடனே பளிச்சுன்னு தெரியும்!"
            ),
            "key_points": [
                "முதல்ல மெதுவா (Light touch) — பென்சிலை அழுத்தாதீங்க!",
                "பெரிய வடிவம் சரியா வந்தாலே உங்க படம் அழகா இருக்கும்! 🌟",
                "கீழே இருக்கிற Tips-ஐ ஒரு தடவை 🔊 Listen பண்ணிக் கேளுங்க!",
            ],
            "common_mistakes": [
                "தவறு: ஆரம்பத்திலேயே ரொம்ப அழுத்தி கருப்பா வரையறது (erase பண்ண கஷ்டமா இருக்கும்).",
                "தவறு: பெரிய வடிவத்தை விட்டுட்டு சின்ன கண்ணு/வாய் detail-க்குத் தாவறது.",
            ],
            "next_action": "புரிஞ்சிடுச்சா? 🎉 இனி Step 3-ல நம்ம ரெண்டு பேரும் சேர்ந்து வரைவோம்!",
            "requires_task": False,
        },
        {
            "step_order": 3,
            "title": "என் கூட சேர்ந்து வரைங்க! (Draw With Me!)",
            "explanation_ta": (
                f"ரெடியா? 🎨 மேல ஓடுற Motion Video-வ பார்த்துகிட்டே நீங்களும் பேப்பர்ல மெதுவா வரைங்க!\n\n"
                "3 சின்ன ஸ்டெப்ஸ் மட்டும்:\n"
                "• 🟢 **முதல் நிமிஷம்:** மெல்லிசா வெளி வடிவத்தைப் (Light Shape) போடுங்க.\n"
                "• 🟡 **ரெண்டாவது நிமிஷம்:** நிழல் (Shadow) வர்ற இடத்தை லேசா கோடு போட்டுக் காட்டுங்க.\n"
                "• 🔵 **மூணாவது நிமிஷம்:** கொஞ்சம் அழகா tidy பண்ணி, ஒரு போட்டோ எடுங்க!"
            ),
            "english_terms": [{"term": "Light Shape", "note": "மெல்லிய முதல் வடிவம்"}, {"term": "Shadow", "note": "நிழல் பகுதி"}, {"term": "Practice", "note": "ஜாலியான பயிற்சி"}],
            "plate_key": lesson.demo_plate_key or "shading_sphere",
            "practical_example": "தவறு ஆனா கவலையே படாதீங்க! ❤️ ரப்பர் (Eraser) நம்ம பெஸ்ட் ஃப்ரெண்ட் — அழிச்சிட்டு மீண்டும் ஜாலியா வரைங்க!",
            "key_points": [
                "Motion Video-வ Pause பண்ணி, ஒவ்வொரு கோட்டையும் மெதுவா copy பண்ணுங்க.",
                "அழகா வரணும்னு அவசரம் இல்லை — try பண்றதே பெரிய வெற்றி! 🏆",
                "வரைஞ்சதைப் போட்டோ எடுத்துக் கீழே upload பண்ணி 2 வரி எழுதுங்க.",
            ],
            "common_mistakes": [
                "தவறு: தப்பு வந்ததும் பேப்பரைக் கிழிக்கிறது — வேண்டவே வேண்டாம்!",
                "தவறு: மூச்சைப் பிடிச்சுக்கிட்டு இறுக்கமா பென்சிலைப் பிடிக்கிறது — ஃப்ரீயா பிடிங்க!",
            ],
            "next_action": "நீங்க என்ன வரைஞ்சீங்கன்னு கீழே 2–3 சின்ன வரியில் எழுதி (போட்டோவும் சேர்க்கலாம்!) Submit பண்ணுங்க! ⭐",
            "requires_task": True,
            "task_title": f"குட்டிப் பயிற்சி: {title}",
            "task_prompt": (
                f"ரொம்ப ஈஸி! கீழே 2–3 சின்ன வரியில் சொல்லுங்க: '{title}' வரைஞ்சப்போ எந்த shape / line / light & shadow உங்களுக்குப் பிடிச்சது? "
                "(வேணும்னா உங்க drawing photo/screenshot-யும் upload பண்ணுங்க!)"
            ),
            "task_type": "mixed",
            "expected_keywords": keywords_core,
            "min_answer_chars": 30,
        },
        {
            "step_order": 4,
            "title": "தப்பு vs சரி விளையாட்டு! (Oops vs Yay!)",
            "explanation_ta": (
                "மேல இருக்கிற Motion Video-வ பாருங்க! 👀\n\n"
                "❌ **இடது பக்கம் (Wrong):** ரொம்ப அழுத்தி, ஆடிக்கிட்டே, நிழல் இல்லாம வரைஞ்சிருக்கு.\n"
                "✅ **வலது பக்கம் (Right):** மெதுவா, வட்டமா, அழகான நிழலோட இருக்கு!\n\n"
                "உங்க படத்துல ஒரே ஒரு சின்ன விஷயத்தை மட்டும் சரி பண்ணிப் பாருங்க — உடனே படம் மேஜிக் மாதிரி அழகாகும்! ✨"
            ),
            "english_terms": [{"term": "Wrong vs Right", "note": "தப்பு vs சரி ஒப்பீடு"}, {"term": "Mirror Check", "note": "கண்ணாடியில பார்க்குறது"}, {"term": "Soft Shadow", "note": "மிருதுவான நிழல்"}],
            "plate_key": lesson.reference_plate_key or "shading_sphere",
            "practical_example": "மேஜிக் ட்ரிக் 🪞: உங்க படத்தை 2 அடி தூரம் தள்ளி வச்சுப் பாருங்க — எங்க கோணலா இருக்குன்னு உடனே தெரியும்!",
            "key_points": [
                "மெல்லிசா வரையுங்க — அப்போதான் ஈஸியா சரி பண்ணலாம்.",
                "நிழல் (Shadow) கொஞ்சம் அடர் ஆக்கினா படம் 3D மாதிரி நிக்கும்!",
                "நீங்க முதல்ல வரைஞ்சதை விட இப்போ 2 மடங்கு சூப்பரா வரும்! 💪",
            ],
            "common_mistakes": [
                "தவறு: ஒரே இடத்துல ரப்பர் போட்டுப் பேப்பரைக் கிழிக்கிறது.",
                "தவறு: நிழல் போடாம வெறும் outline மட்டும் விட்டுறது.",
            ],
            "next_action": "சரி பண்ணியாச்சா? அடுத்த Step 5-ல உங்க சூப்பர் ஸ்டார் படத்தைச் சமர்ப்பிக்கலாம்! 🌟",
            "requires_task": False,
        },
        {
            "step_order": 5,
            "title": "உங்க சூப்பர் ஸ்டார் படம்! (Finish & Submit!)",
            "explanation_ta": (
                f"ஹூரே! 🎉 நீங்க '{title}' பாடத்தோட கடைசிப் படிக்கு வந்துட்டீங்க!\n\n"
                "இப்போ உங்க அழகான படத்துல:\n"
                "1️⃣ இருண்ட இடங்களைக் கொஞ்சம் அடர் ஆக்குங்க (Deep Shadow).\n"
                "2️⃣ வெள்ளை ஒளிப் புள்ளியைப் பளபளன்னு விட்டுடுங்க (Highlight ✨).\n"
                "3️⃣ கீழே ஒரு மூலையில **உங்க பெயரை** அழகா எழுதுங்க (Sign)!\n\n"
                "இப்போ தெளிவான வெளிச்சத்துல போட்டோ எடுத்து கீழே Submit பண்ணுங்க! 🏆"
            ),
            "english_terms": [{"term": "Highlight", "note": "பளபளக்கும் வெள்ளைப் புள்ளி"}, {"term": "Signature", "note": "உங்க பெயர்"}, {"term": "Final Submit", "note": "இறுதிப் படச் சமர்ப்பிப்பு"}],
            "plate_key": lesson.demo_plate_key or "composition_thirds",
            "practical_example": "AI நண்பன் உங்க படத்தைப் பார்த்து, என்ன சூப்பர் + எதை இன்னும் அழகாக்கலாம்னு உடனே சொல்லுவான்! சரி பண்ணி மீண்டும் அனுப்பலாம்! 😊",
            "key_points": [
                "பளிச்சுன்னு வெளிச்சத்துல (Daylight) போட்டோ எடுங்க.",
                "என்ன கத்துக்கிட்டீங்க, என்ன நல்லா வந்துச்சுன்னு 2 வரி எழுதுங்க.",
                "70+ மார்க் வந்ததும் அடுத்த பாடம் தானா திறந்துடும்! 🚀",
            ],
            "common_mistakes": [
                "தவறு: இருட்டான மங்கலான போட்டோவை அனுப்புறது.",
                "தவறு: குறிப்பு எதுவுமே எழுதாம வெறுமனே submit பண்றது.",
            ],
            "next_action": "போட்டோ + 2 வரி எழுதி Submit பண்ணுங்க — உங்க ஸ்டார் பேட்ஜ் காத்திருக்கு! ⭐",
            "requires_task": True,
            "task_title": f"இறுதிச் சமர்ப்பிப்பு: {title}",
            "task_prompt": (
                f"உங்க இறுதி '{title}' படத்தைப் பதிவேற்றி (photo/screenshot/PDF), "
                "என்ன கத்துக்கிட்டீங்க (line, shape, shadow, practice, improve)ன்னு ஈஸியான 2–3 வரியில் எழுதுங்க! 😊"
            ),
            "task_type": "mixed",
            "expected_keywords": list(dict.fromkeys(keywords_core[:3] + ["shadow", "practice", "improve"])),
            "min_answer_chars": 35,
        },
    ]


class Command(BaseCommand):
    help = "Non-destructively upgrades all existing courses and lessons with Tamil video guidance and kid-friendly step-by-step LessonSteps."

    def add_arguments(self, parser):
        parser.add_argument("--refresh-copy", action="store_true", help="Refresh existing step text to ultra-simple kid-friendly Tamil without losing progress or submissions.")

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

            # Idempotently populate 5 interactive LessonSteps, OR refresh copy + master_guide non-destructively!
            lvl_num = lesson_lvl_num = l.module.level.level_number if (l.module_id and l.module.level_id) else 1
            if l.steps.count() == 0:
                step_defs = _build_steps_for_lesson(l)
                models.LessonStep.objects.bulk_create([
                    models.LessonStep(
                        lesson=l,
                        master_guide=build_master_guide(
                            l.course.title, l.title, sd.get("plate_key", l.reference_plate_key),
                            lvl_num, sd["step_order"], l.materials_required or [],
                        ),
                        **sd,
                    ) for sd in step_defs
                ])
                steps_created += len(step_defs)
            elif options.get("refresh_copy"):
                step_defs = _build_steps_for_lesson(l)
                existing_map = {s.step_order: s for s in l.steps.all()}
                for sd in step_defs:
                    ex = existing_map.get(sd["step_order"])
                    if ex:
                        for k, v in sd.items():
                            setattr(ex, k, v)
                        ex.master_guide = build_master_guide(
                            l.course.title, l.title, sd.get("plate_key", l.reference_plate_key),
                            lvl_num, sd["step_order"], l.materials_required or [],
                        )
                        ex.save()
                        steps_created += 1

        self.stdout.write(self.style.SUCCESS(
            f"LMS Upgrade Complete! Courses updated={c_updated}/{courses.count()}, "
            f"Lessons updated={l_updated}/{lessons.count()}, New LessonSteps created={steps_created}, "
            f"Total LessonSteps in DB={models.LessonStep.objects.count()}"
        ))
