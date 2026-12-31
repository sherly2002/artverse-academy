import base64
import json
import os
import uuid
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.db.models import Count, Q, Sum
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods

from . import models, services
from .ai_feedback import generate_ai_feedback
from .step_evaluator import parse_youtube_embed_url, youtube_search_url
from .svg_plates import render_plate


@ensure_csrf_cookie
def spa_entry(request):
    return render(request, "index.html")


def serve_svg_plate(request, plate_key):
    svg = render_plate(plate_key)
    resp = HttpResponse(svg, content_type="image/svg+xml; charset=utf-8")
    resp["Cache-Control"] = "public, max-age=300, must-revalidate"
    return resp


def _json_body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        return {}


def _require_auth(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required."}, status=401)
    return None


def _require_admin(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required."}, status=401)
    profile = services.get_or_create_profile(request.user)
    if not (request.user.is_staff or profile.role == "admin"):
        return JsonResponse({"error": "Admin privileges required."}, status=403)
    return None


def _validate_uploaded_image(uploaded_file):
    if not uploaded_file:
        return "No image file provided."
    ext = os.path.splitext(uploaded_file.name or "")[1].lower()
    if ext not in settings.ARTVERSE_ALLOWED_IMAGE_EXTS:
        return f"Unsupported file format '{ext}'. Allowed: JPG, PNG, WebP, GIF, BMP."
    if uploaded_file.size > settings.ARTVERSE_MAX_UPLOAD_BYTES:
        return "Image exceeds maximum allowed size of 15 MB."
    return None


def _decode_data_url_image(data_url: str, prefix: str = "studio"):
    if not data_url or not data_url.startswith("data:image/"):
        return None, "Invalid image data."
    try:
        header, encoded = data_url.split(",", 1)
        mime = header.split(";")[0].split(":")[1].lower()
        ext_map = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}
        ext = ext_map.get(mime, "png")
        raw = base64.b64decode(encoded)
        if len(raw) > settings.ARTVERSE_MAX_UPLOAD_BYTES:
            return None, "Canvas export exceeds 15 MB limit."
        filename = f"{prefix}_{uuid.uuid4().hex[:12]}.{ext}"
        return ContentFile(raw, name=filename), None
    except Exception:
        return None, "Failed to decode canvas image."


def _serialize_user(user):
    profile = services.get_or_create_profile(user)
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "display_name": profile.display_name or user.get_full_name() or user.username,
        "role": "admin" if (user.is_staff or profile.role == "admin") else "student",
        "bio": profile.bio,
        "avatar_url": profile.avatar.url if profile.avatar else None,
        "theme": profile.theme,
        "experience_level": profile.experience_level,
        "daily_goal_minutes": profile.daily_goal_minutes,
        "weekly_goal_hours": profile.weekly_goal_hours,
        "weekly_goal_artworks": profile.weekly_goal_artworks,
        "selected_medium_ids": list(profile.selected_mediums.values_list("id", flat=True)),
        "focus_skills": profile.focus_skills or [],
        "email_reminders": profile.email_reminders,
        "date_joined": user.date_joined.date().isoformat(),
    }


def _serialize_artwork(a, include_feedback=False):
    data = {
        "id": a.id,
        "title": a.title,
        "medium_id": a.medium_id,
        "medium_name": a.medium.name if a.medium else "Unassigned",
        "medium_slug": a.medium.slug if a.medium else None,
        "course_id": a.course_id,
        "course_title": a.course.title if a.course else None,
        "course_slug": a.course.slug if a.course else None,
        "lesson_id": a.lesson_id,
        "parent_artwork_id": a.parent_artwork_id,
        "version_number": a.version_number,
        "revision_count": a.revisions.count(),
        "image_url": a.image.url if a.image else None,
        "reference_url": a.reference_image.url if a.reference_image else None,
        "creation_date": a.creation_date.isoformat(),
        "difficulty_level": a.difficulty_level,
        "category_tag": a.category_tag,
        "description": a.description,
        "personal_notes": a.personal_notes,
        "source": a.source,
        "is_portrait": a.is_portrait,
        "is_professional_project": a.is_professional_project,
        "width": a.width,
        "height": a.height,
        "image_metrics": a.image_metrics or {},
        "feedback_count": a.feedbacks.count(),
        "has_teacher_review": a.feedbacks.filter(feedback_type="teacher").exists(),
        "created_at": a.created_at.isoformat(),
    }
    if include_feedback:
        data["feedbacks"] = [_serialize_feedback(fb) for fb in a.feedbacks.select_related("author").all()]
        # Include version chain
        root = a
        while root.parent_artwork_id:
            root = root.parent_artwork
        chain = [root]
        queue = list(root.revisions.order_by("version_number", "created_at"))
        while queue:
            cur = queue.pop(0)
            chain.append(cur)
            queue.extend(list(cur.revisions.order_by("version_number", "created_at")))
        data["versions"] = [
            {
                "id": v.id,
                "version_number": v.version_number,
                "title": v.title,
                "creation_date": v.creation_date.isoformat(),
                "image_url": v.image.url if v.image else None,
            }
            for v in chain
        ]
    return data


def _serialize_feedback(fb):
    return {
        "id": fb.id,
        "feedback_type": fb.feedback_type,
        "author_name": (
            "ARTVERSE AI Heuristic Engine"
            if fb.feedback_type == "ai"
            else (fb.author.profile.display_name if (fb.author and hasattr(fb.author, "profile")) else (fb.author.username if fb.author else "Academy Instructor"))
        ),
        "is_verified_teacher": fb.feedback_type == "teacher",
        "overall_score": fb.overall_score,
        "summary": fb.summary,
        "drawing_accuracy": fb.drawing_accuracy,
        "proportion_analysis": fb.proportion_analysis,
        "shape_analysis": fb.shape_analysis,
        "shading_analysis": fb.shading_analysis,
        "value_distribution": fb.value_distribution,
        "composition_feedback": fb.composition_feedback,
        "texture_feedback": fb.texture_feedback,
        "strengths": fb.strengths or [],
        "improvements": fb.improvements or [],
        "suggested_exercises": fb.suggested_exercises or [],
        "reference_comparison": fb.reference_comparison or {},
        "metrics_snapshot": fb.metrics_snapshot or {},
        "disclaimer": fb.disclaimer,
        "created_at": fb.created_at.isoformat(),
    }


# ---------- PUBLIC SUMMARY & AUTH ----------

@require_http_methods(["GET"])
def api_public_stats(request):
    return JsonResponse({
        "total_mediums": models.ArtMedium.objects.count(),
        "total_courses": models.Course.objects.filter(is_published=True).count(),
        "total_lessons": models.Lesson.objects.filter(course__is_published=True).count(),
        "total_categories": models.ArtCategory.objects.count(),
        "total_materials": models.MaterialGuide.objects.count(),
        "total_history": models.ArtHistoryEntry.objects.count(),
        "featured_courses": [
            {
                "id": c.id,
                "slug": c.slug,
                "title": c.title,
                "subtitle": c.subtitle,
                "course_type": c.course_type,
                "plate_key": c.plate_key,
                "estimated_hours": c.estimated_hours,
                "lesson_count": c.lessons.count(),
            }
            for c in models.Course.objects.filter(is_published=True, is_featured=True)[:6]
        ],
    })


@ensure_csrf_cookie
@require_http_methods(["GET"])
def api_auth_me(request):
    token = get_token(request)
    if not request.user.is_authenticated:
        return JsonResponse({"authenticated": False, "user": None, "csrf_token": token})
    return JsonResponse({"authenticated": True, "user": _serialize_user(request.user), "csrf_token": token})


@require_http_methods(["POST"])
def api_auth_register(request):
    data = _json_body(request)
    username = (data.get("username") or "").strip().lower()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    display_name = (data.get("display_name") or "").strip() or username
    selected_medium_ids = data.get("selected_medium_ids") or []

    if not username or len(username) < 3:
        return JsonResponse({"error": "Username must be at least 3 characters."}, status=400)
    if not email or "@" not in email:
        return JsonResponse({"error": "Please enter a valid email address."}, status=400)
    if len(password) < 6:
        return JsonResponse({"error": "Password must be at least 6 characters."}, status=400)
    if User.objects.filter(username=username).exists():
        return JsonResponse({"error": "That username is already registered."}, status=400)
    if User.objects.filter(email=email).exists():
        return JsonResponse({"error": "That email address is already registered."}, status=400)

    user = User.objects.create_user(username=username, email=email, password=password, first_name=display_name[:30])
    profile = services.get_or_create_profile(user)
    profile.display_name = display_name
    profile.role = "student"
    profile.experience_level = data.get("experience_level") or "Level 1 – Absolute Beginner"
    profile.save()
    if selected_medium_ids:
        profile.selected_mediums.set(models.ArtMedium.objects.filter(id__in=selected_medium_ids))

    # Automatically enroll in Art Fundamentals so student starts with a clear zero-to-mastery anchor
    fund = models.Course.objects.filter(course_type="foundation", is_published=True).first()
    if fund:
        models.CourseEnrollment.objects.get_or_create(user=user, course=fund)

    login(request, user)
    services.log_activity(user, "student_registered", f"New student account created: {username}")
    return JsonResponse({"authenticated": True, "user": _serialize_user(user)}, status=201)


@require_http_methods(["POST"])
def api_auth_login(request):
    data = _json_body(request)
    identifier = (data.get("username") or "").strip().lower()
    password = data.get("password") or ""
    if not identifier or not password:
        return JsonResponse({"error": "Please enter both username/email and password."}, status=400)

    username = identifier
    if "@" in identifier:
        u = User.objects.filter(email__iexact=identifier).first()
        if u:
            username = u.username

    user = authenticate(request, username=username, password=password)
    if not user:
        return JsonResponse({"error": "Invalid credentials. Please check your username and password."}, status=401)
    login(request, user)
    services.log_activity(user, "student_login", f"Signed in: {user.username}")
    return JsonResponse({"authenticated": True, "user": _serialize_user(user)})


@require_http_methods(["POST"])
def api_auth_logout(request):
    if request.user.is_authenticated:
        services.log_activity(request.user, "student_logout", f"Signed out: {request.user.username}")
    logout(request)
    return JsonResponse({"authenticated": False, "ok": True})


# ---------- DASHBOARD ----------

@require_http_methods(["GET"])
def api_dashboard(request):
    err = _require_auth(request)
    if err:
        return err
    user = request.user
    profile = services.get_or_create_profile(user)
    progress = services.compute_overall_progress(user)
    skills = services.compute_student_skills(user)
    recs = services.get_personalized_recommendations(user)

    # Today's daily challenge
    dailies = list(models.DailyChallenge.objects.filter(challenge_type="daily"))
    day_idx = timezone.localdate().toordinal() % len(dailies) if dailies else 0
    today_challenge = None
    if dailies:
        ch = dailies[day_idx]
        done_today = models.ChallengeSubmission.objects.filter(user=user, challenge=ch, submitted_date=timezone.localdate()).exists()
        today_challenge = {
            "id": ch.id,
            "title": ch.title,
            "challenge_type": ch.challenge_type,
            "difficulty": ch.difficulty,
            "target_skill": models.SKILL_LABELS.get(ch.target_skill, ch.target_skill),
            "estimated_minutes": ch.estimated_minutes,
            "description": ch.description,
            "plate_key": ch.plate_key,
            "completed_today": done_today,
        }

    recent_artworks = [_serialize_artwork(a) for a in models.Artwork.objects.filter(user=user)[:6]]

    # Achievements summary
    unlocked_map = {ua.achievement_id: ua.unlocked_at.isoformat() for ua in models.UserAchievement.objects.filter(user=user)}
    achievements = [
        {
            "key": a.key,
            "title": a.title,
            "description": a.description,
            "category": a.category,
            "icon": a.icon,
            "criteria_label": a.criteria_label,
            "unlocked": a.id in unlocked_map,
            "unlocked_at": unlocked_map.get(a.id),
        }
        for a in models.Achievement.objects.all()
    ]

    # Weekly goals
    weekly_goals = {
        "target_hours": profile.weekly_goal_hours,
        "completed_hours": progress["week_practice_hours"],
        "target_artworks": profile.weekly_goal_artworks,
        "completed_artworks": progress["week_artworks"],
        "daily_goal_minutes": profile.daily_goal_minutes,
        "today_minutes": progress["today_practice_minutes"],
    }

    # Current month quick summary
    today = timezone.localdate()
    month_minutes = models.PracticeSession.objects.filter(
        user=user, session_date__year=today.year, session_date__month=today.month
    ).aggregate(s=Sum("duration_minutes"))["s"] or 0
    month_lessons = models.LessonProgress.objects.filter(
        user=user, status="completed", completed_at__year=today.year, completed_at__month=today.month
    ).count()
    month_artworks = models.Artwork.objects.filter(
        user=user, creation_date__year=today.year, creation_date__month=today.month
    ).count()

    return JsonResponse({
        "user": _serialize_user(user),
        "progress": progress,
        "skills": skills,
        "recommendations": recs,
        "daily_challenge": today_challenge,
        "recent_artworks": recent_artworks,
        "weekly_goals": weekly_goals,
        "achievements": achievements,
        "achievements_unlocked": len(unlocked_map),
        "achievements_total": len(achievements),
        "current_month": {
            "year": today.year,
            "month": today.month,
            "label": today.strftime("%B %Y"),
            "practice_hours": round(month_minutes / 60.0, 2),
            "lessons_completed": month_lessons,
            "artworks_created": month_artworks,
        },
    })


# ---------- ART MEDIUMS, CATEGORIES, COURSES ----------

@require_http_methods(["GET"])
def api_catalog_categories(request):
    cats = models.ArtCategory.objects.prefetch_related("mediums", "courses").all()
    out = []
    for c in cats:
        out.append({
            "id": c.id,
            "slug": c.slug,
            "name": c.name,
            "description": c.description,
            "section": c.section,
            "medium_count": c.mediums.count(),
            "course_count": c.courses.filter(is_published=True).count(),
        })
    return JsonResponse({"categories": out})


@require_http_methods(["GET"])
def api_mediums(request):
    q = (request.GET.get("q") or "").strip()
    cat_slug = (request.GET.get("category") or "").strip()
    qs = models.ArtMedium.objects.select_related("category").all()
    if cat_slug and cat_slug != "all":
        qs = qs.filter(category__slug=cat_slug)
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(summary__icontains=q) | Q(category__name__icontains=q))

    selected_ids = set()
    prog_map = {}
    if request.user.is_authenticated:
        profile = services.get_or_create_profile(request.user)
        selected_ids = set(profile.selected_mediums.values_list("id", flat=True))
        comp_ids = set(models.LessonProgress.objects.filter(user=request.user, status="completed").values_list("lesson_id", flat=True))
        for m in qs:
            lids = list(models.Lesson.objects.filter(course__medium=m, course__is_published=True).values_list("id", flat=True))
            prog_map[m.id] = round((sum(1 for i in lids if i in comp_ids) / len(lids)) * 100.0, 1) if lids else 0.0

    items = []
    for m in qs:
        course = m.courses.filter(is_published=True).first()
        items.append({
            "id": m.id,
            "slug": m.slug,
            "name": m.name,
            "category_id": m.category_id,
            "category_slug": m.category.slug,
            "category_name": m.category.name,
            "summary": m.summary,
            "history_note": m.history_note,
            "starter_tools": m.starter_tools or [],
            "plate_key": m.plate_key,
            "is_custom": m.is_custom,
            "course_slug": course.slug if course else None,
            "course_lessons": course.lessons.count() if course else 0,
            "is_selected": m.id in selected_ids,
            "progress_pct": prog_map.get(m.id, 0.0),
        })
    return JsonResponse({"mediums": items, "total": len(items)})


@require_http_methods(["POST"])
def api_medium_toggle_interest(request, medium_id):
    err = _require_auth(request)
    if err:
        return err
    m = get_object_or_404(models.ArtMedium, id=medium_id)
    profile = services.get_or_create_profile(request.user)
    if profile.selected_mediums.filter(id=m.id).exists():
        profile.selected_mediums.remove(m)
        selected = False
    else:
        profile.selected_mediums.add(m)
        selected = True
    return JsonResponse({"ok": True, "medium_id": m.id, "is_selected": selected})


@require_http_methods(["GET"])
def api_courses(request):
    q = (request.GET.get("q") or "").strip()
    course_type = (request.GET.get("type") or "").strip()
    cat_slug = (request.GET.get("category") or "").strip()

    qs = models.Course.objects.filter(is_published=True).select_related("category", "medium")
    if course_type and course_type != "all":
        qs = qs.filter(course_type=course_type)
    if cat_slug and cat_slug != "all":
        qs = qs.filter(category__slug=cat_slug)
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(subtitle__icontains=q))

    enrolled_ids = set()
    comp_ids = set()
    if request.user.is_authenticated:
        enrolled_ids = set(models.CourseEnrollment.objects.filter(user=request.user).values_list("course_id", flat=True))
        comp_ids = set(models.LessonProgress.objects.filter(user=request.user, status="completed").values_list("lesson_id", flat=True))

    out = []
    for c in qs:
        lids = list(c.lessons.values_list("id", flat=True))
        done = sum(1 for i in lids if i in comp_ids)
        total = len(lids)
        out.append({
            "id": c.id,
            "slug": c.slug,
            "title": c.title,
            "subtitle": c.subtitle,
            "course_type": c.course_type,
            "category_name": c.category.name if c.category else "General",
            "category_slug": c.category.slug if c.category else "",
            "medium_id": c.medium_id,
            "medium_name": c.medium.name if c.medium else None,
            "description": c.description,
            "plate_key": c.plate_key,
            "estimated_hours": c.estimated_hours,
            "is_featured": c.is_featured,
            "level_count": c.levels.count(),
            "lesson_count": total,
            "completed_lessons": done,
            "progress_pct": round((done / total) * 100.0, 1) if total else 0.0,
            "enrolled": c.id in enrolled_ids,
        })
    return JsonResponse({"courses": out, "total": len(out)})


@require_http_methods(["GET"])
def api_course_detail(request, slug):
    course = get_object_or_404(models.Course.objects.select_related("category", "medium"), slug=slug, is_published=True)
    lock_state = {}
    enrolled = False
    if request.user.is_authenticated:
        lock_state = services.get_lesson_lock_state(request.user, course)
        enrolled = models.CourseEnrollment.objects.filter(user=request.user, course=course).exists()
    else:
        first_seen = False
        for l in course.lessons.order_by("global_order"):
            lock_state[l.id] = {"status": "available" if not first_seen else "locked", "progress": None}
            first_seen = True

    levels_out = []
    total_lessons = 0
    done_lessons = 0
    for lvl in course.levels.prefetch_related("modules__lessons").order_by("level_number"):
        mods_out = []
        for mod in lvl.modules.order_by("order", "id"):
            lessons_out = []
            for l in mod.lessons.order_by("order_in_module", "global_order"):
                st = lock_state.get(l.id, {"status": "available", "progress": None})
                total_lessons += 1
                if st["status"] == "completed":
                    done_lessons += 1
                prog = st["progress"]
                st_ids = list(l.steps.values_list("id", flat=True))
                st_done = 0
                st_corr = 0
                if request.user.is_authenticated and st_ids:
                    st_done = models.StepProgress.objects.filter(user=request.user, step_id__in=st_ids, status__in=("completed", "approved")).count()
                    st_corr = models.StepProgress.objects.filter(user=request.user, step_id__in=st_ids, status="needs_correction").count()
                lessons_out.append({
                    "id": l.id,
                    "slug": l.slug,
                    "global_order": l.global_order,
                    "title": l.title,
                    "difficulty_level": l.difficulty_level,
                    "estimated_minutes": l.estimated_minutes,
                    "is_project": l.is_project,
                    "status": st["status"],
                    "quiz_score": prog.quiz_score if prog else None,
                    "plate_key": l.reference_plate_key,
                    "steps_total": len(st_ids),
                    "steps_done": st_done,
                    "steps_correction": st_corr,
                    "has_embed_video": bool(parse_youtube_embed_url(l.demo_video_url)),
                })
            mods_out.append({
                "id": mod.id,
                "title": mod.title,
                "description": mod.description,
                "lessons": lessons_out,
            })
        levels_out.append({
            "id": lvl.id,
            "level_number": lvl.level_number,
            "title": lvl.title,
            "summary": lvl.summary,
            "focus_outcome": lvl.focus_outcome,
            "final_project_title": lvl.final_project_title,
            "final_project_brief": lvl.final_project_brief,
            "modules": mods_out,
        })

    course_embed = parse_youtube_embed_url(course.tamil_video_url)
    course_search_q = course.tamil_video_search_query or f"{course.title} tutorial in tamil"
    return JsonResponse({
        "course": {
            "id": course.id,
            "slug": course.slug,
            "title": course.title,
            "subtitle": course.subtitle,
            "course_type": course.course_type,
            "category_name": course.category.name if course.category else "General",
            "medium_id": course.medium_id,
            "medium_name": course.medium.name if course.medium else None,
            "description": course.description,
            "introduction_ta": course.introduction_ta,
            "skill_level_tier": course.skill_level_tier,
            "tamil_video": {
                "url": course.tamil_video_url,
                "embed_url": course_embed,
                "is_embedded": bool(course_embed),
                "title": course.tamil_video_title or f"{course.title} — Tamil Tutorial",
                "description": course.tamil_video_description or "",
                "search_url": youtube_search_url(course_search_q),
                "search_query": course_search_q,
            },
            "outcomes": course.outcomes or [],
            "plate_key": course.plate_key,
            "estimated_hours": course.estimated_hours,
            "enrolled": enrolled,
            "total_lessons": total_lessons,
            "completed_lessons": done_lessons,
            "progress_pct": round((done_lessons / total_lessons) * 100.0, 1) if total_lessons else 0.0,
            "levels": levels_out,
        }
    })


@require_http_methods(["POST"])
def api_course_enroll(request, slug):
    err = _require_auth(request)
    if err:
        return err
    course = get_object_or_404(models.Course, slug=slug, is_published=True)
    enrollment, created = models.CourseEnrollment.objects.get_or_create(user=request.user, course=course)
    enrollment.last_accessed_at = timezone.now()
    enrollment.save()
    if created:
        services.log_activity(request.user, "course_enrolled", f"Enrolled in {course.title}")
    return JsonResponse({"ok": True, "enrolled": True, "course_slug": course.slug})


# ---------- LESSON SYSTEM ----------

@require_http_methods(["GET"])
def api_lesson_detail(request, lesson_id):
    err = _require_auth(request)
    if err:
        return err
    lesson = get_object_or_404(models.Lesson.objects.select_related("course", "module__level"), id=lesson_id)
    course = lesson.course
    lock_state = services.get_lesson_lock_state(request.user, course)
    st = lock_state.get(lesson.id, {"status": "available", "progress": None})
    if st["status"] == "locked":
        return JsonResponse({
            "error": "This lesson is locked. Complete the previous lesson to unlock it.",
            "locked": True,
            "course_slug": course.slug,
        }, status=403)

    # Ensure enrollment & mark last access
    enr, _ = models.CourseEnrollment.objects.get_or_create(user=request.user, course=course)
    enr.last_accessed_at = timezone.now()
    enr.save()

    prog = st["progress"]
    all_lessons = list(course.lessons.order_by("global_order", "id"))
    idx = next((i for i, x in enumerate(all_lessons) if x.id == lesson.id), 0)
    prev_lesson = all_lessons[idx - 1] if idx > 0 else None
    next_lesson = all_lessons[idx + 1] if idx + 1 < len(all_lessons) else None

    # Hide answer_index from quiz until submitted, or send safe question list
    safe_quiz = [
        {"index": i, "q": q.get("q", ""), "options": q.get("options", [])}
        for i, q in enumerate(lesson.assessment_questions or [])
    ]

    submissions = [
        {
            "id": s.id,
            "status": s.status,
            "notes": s.notes,
            "teacher_feedback": s.teacher_feedback,
            "teacher_grade": s.teacher_grade,
            "artwork_url": s.artwork.image.url if (s.artwork and s.artwork.image) else None,
            "submitted_at": s.submitted_at.isoformat(),
            "reviewed_at": s.reviewed_at.isoformat() if s.reviewed_at else None,
        }
        for s in models.AssignmentSubmission.objects.filter(user=request.user, lesson=lesson).select_related("artwork")
    ]

    return JsonResponse({
        "lesson": {
            "id": lesson.id,
            "title": lesson.title,
            "course_id": course.id,
            "course_slug": course.slug,
            "course_title": course.title,
            "medium_id": course.medium_id,
            "medium_name": course.medium.name if course.medium else None,
            "level_number": lesson.module.level.level_number,
            "level_title": lesson.module.level.title,
            "module_title": lesson.module.title,
            "global_order": lesson.global_order,
            "total_course_lessons": len(all_lessons),
            "difficulty_level": lesson.difficulty_level,
            "estimated_minutes": lesson.estimated_minutes,
            "learning_objectives": lesson.learning_objectives or [],
            "materials_required": lesson.materials_required or [],
            "reference_plate_key": lesson.reference_plate_key,
            "reference_image_url": lesson.reference_image.url if lesson.reference_image else None,
            "demo_plate_key": lesson.demo_plate_key,
            "demo_image_url": lesson.demo_image.url if lesson.demo_image else None,
            "demo_video_url": lesson.demo_video_url,
            "step_by_step": lesson.step_by_step or [],
            "technique_explanation": lesson.technique_explanation,
            "common_mistakes": lesson.common_mistakes or [],
            "how_to_correct": lesson.how_to_correct or [],
            "professional_tips": lesson.professional_tips or [],
            "practice_exercises": lesson.practice_exercises or [],
            "homework_assignment": lesson.homework_assignment or {},
            "assessment_questions": safe_quiz,
            "primary_skills": [
                {"key": k, "label": models.SKILL_LABELS.get(k, k)}
                for k in (lesson.primary_skills or [])
            ],
            "is_project": lesson.is_project,
            "status": st["status"],
            "progress": {
                "completed_exercises": prog.completed_exercises if prog else [],
                "quiz_score": prog.quiz_score if prog else None,
                "quiz_passed": prog.quiz_passed if prog else False,
                "homework_submitted": prog.homework_submitted if prog else False,
                "notes": prog.notes if prog else "",
                "time_spent_minutes": prog.time_spent_minutes if prog else 0,
                "completed_at": prog.completed_at.isoformat() if (prog and prog.completed_at) else None,
            },
            "submissions": submissions,
            "prev_lesson": {"id": prev_lesson.id, "title": prev_lesson.title} if prev_lesson else None,
            "next_lesson": {
                "id": next_lesson.id,
                "title": next_lesson.title,
                "unlocked": lock_state.get(next_lesson.id, {}).get("status") != "locked",
            } if next_lesson else None,
        }
    })


@require_http_methods(["POST"])
def api_lesson_toggle_exercise(request, lesson_id):
    err = _require_auth(request)
    if err:
        return err
    lesson = get_object_or_404(models.Lesson, id=lesson_id)
    data = _json_body(request)
    idx = int(data.get("index", 0))
    prog, _ = models.LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)
    done = set(prog.completed_exercises or [])
    if idx in done:
        done.remove(idx)
    else:
        done.add(idx)
    prog.completed_exercises = sorted(done)
    if "notes" in data:
        prog.notes = data["notes"]
    prog.save()
    return JsonResponse({"ok": True, "completed_exercises": prog.completed_exercises})


@require_http_methods(["POST"])
def api_lesson_submit_quiz(request, lesson_id):
    err = _require_auth(request)
    if err:
        return err
    lesson = get_object_or_404(models.Lesson, id=lesson_id)
    data = _json_body(request)
    answers = data.get("answers") or {}
    questions = lesson.assessment_questions or []
    if not questions:
        prog, _ = models.LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)
        prog.quiz_score = 100.0
        prog.quiz_passed = True
        prog.save()
        return JsonResponse({"ok": True, "score": 100.0, "passed": True, "results": []})

    correct = 0
    results = []
    for i, q in enumerate(questions):
        chosen = answers.get(str(i))
        expected = q.get("answer_index", 0)
        is_right = chosen is not None and int(chosen) == int(expected)
        if is_right:
            correct += 1
        results.append({
            "index": i,
            "correct": is_right,
            "expected": expected,
            "explanation": q.get("explanation", ""),
        })

    score = round((correct / len(questions)) * 100.0, 1)
    passed = score >= 60.0
    prog, _ = models.LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)
    prog.quiz_score = max(prog.quiz_score or 0.0, score)
    prog.quiz_passed = prog.quiz_passed or passed
    prog.save()

    # Record verified quiz signal on lesson's primary skills
    for sk in (lesson.primary_skills or []):
        if sk in models.SKILL_LABELS:
            models.SkillAssessment.objects.create(
                user=request.user,
                skill_key=sk,
                score=score,
                source="lesson_quiz",
                notes=f"Assessment from '{lesson.title}' ({score:.0f}%)",
            )

    return JsonResponse({"ok": True, "score": score, "passed": passed, "correct": correct, "total": len(questions), "results": results})


@require_http_methods(["POST"])
def api_lesson_complete(request, lesson_id):
    err = _require_auth(request)
    if err:
        return err
    lesson = get_object_or_404(models.Lesson.objects.select_related("course"), id=lesson_id)
    data = _json_body(request)
    lock_state = services.get_lesson_lock_state(request.user, lesson.course)
    if lock_state.get(lesson.id, {}).get("status") == "locked":
        return JsonResponse({"error": "Complete previous lesson first."}, status=403)

    prog, _ = models.LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)
    minutes = int(data.get("minutes_spent") or lesson.estimated_minutes or 20)
    minutes = max(5, min(600, minutes))
    already_completed = prog.status == "completed"
    prog.status = "completed"
    prog.time_spent_minutes = (prog.time_spent_minutes or 0) + (0 if already_completed else minutes)
    if not prog.completed_at:
        prog.completed_at = timezone.now()
    if "notes" in data:
        prog.notes = data["notes"]
    prog.save()

    if not already_completed:
        models.PracticeSession.objects.create(
            user=request.user,
            medium=lesson.course.medium,
            course=lesson.course,
            lesson=lesson,
            source="lesson",
            duration_minutes=minutes,
            session_date=timezone.localdate(),
            notes=f"Completed lesson: {lesson.title}",
        )
        services.log_activity(request.user, "lesson_completed", f"Completed '{lesson.title}' ({lesson.course.title})")

    new_achievements = services.check_and_award_achievements(request.user)
    next_lesson = lesson.course.lessons.filter(global_order__gt=lesson.global_order).order_by("global_order").first()

    return JsonResponse({
        "ok": True,
        "status": "completed",
        "next_lesson": {"id": next_lesson.id, "title": next_lesson.title} if next_lesson else None,
        "new_achievements": new_achievements,
    })


# ---------- ASSIGNMENTS ----------

@require_http_methods(["GET"])
def api_assignments(request):
    err = _require_auth(request)
    if err:
        return err
    # Show enrolled courses' homework assignments + student submissions
    enrolled_ids = list(models.CourseEnrollment.objects.filter(user=request.user).values_list("course_id", flat=True))
    sub_map = {}
    for s in models.AssignmentSubmission.objects.filter(user=request.user).select_related("lesson__course", "artwork"):
        sub_map.setdefault(s.lesson_id, []).append({
            "id": s.id,
            "status": s.status,
            "notes": s.notes,
            "teacher_feedback": s.teacher_feedback,
            "teacher_grade": s.teacher_grade,
            "artwork_id": s.artwork_id,
            "artwork_url": s.artwork.image.url if (s.artwork and s.artwork.image) else None,
            "submitted_at": s.submitted_at.isoformat(),
            "reviewed_at": s.reviewed_at.isoformat() if s.reviewed_at else None,
        })

    qs = models.Lesson.objects.select_related("course__medium").filter(course_id__in=enrolled_ids) if enrolled_ids else models.Lesson.objects.select_related("course__medium").filter(course__is_featured=True)
    items = []
    for l in qs.order_by("course__order", "global_order")[:40]:
        hw = l.homework_assignment or {}
        if hw:
            items.append({
                "lesson_id": l.id,
                "lesson_title": l.title,
                "course_slug": l.course.slug,
                "course_title": l.course.title,
                "medium_name": l.course.medium.name if l.course.medium else "General",
                "difficulty_level": l.difficulty_level,
                "assignment_title": hw.get("title", f"Practice Assignment: {l.title}"),
                "brief": hw.get("brief", ""),
                "criteria": hw.get("criteria", []),
                "estimated_minutes": hw.get("minutes", l.estimated_minutes),
                "submissions": sub_map.get(l.id, []),
                "status": sub_map[l.id][0]["status"] if l.id in sub_map else "pending",
            })
    return JsonResponse({"assignments": items})


@require_http_methods(["POST"])
def api_assignment_submit(request, lesson_id):
    err = _require_auth(request)
    if err:
        return err
    lesson = get_object_or_404(models.Lesson.objects.select_related("course"), id=lesson_id)
    notes = (request.POST.get("notes") or "").strip()
    artwork_id = request.POST.get("artwork_id")
    artwork = None

    if artwork_id:
        artwork = models.Artwork.objects.filter(id=artwork_id, user=request.user).first()
    elif "image" in request.FILES:
        f = request.FILES["image"]
        verr = _validate_uploaded_image(f)
        if verr:
            return JsonResponse({"error": verr}, status=400)
        artwork = models.Artwork.objects.create(
            user=request.user,
            title=f"Assignment: {lesson.title}",
            medium=lesson.course.medium,
            course=lesson.course,
            lesson=lesson,
            image=f,
            difficulty_level=lesson.difficulty_level,
            category_tag="Assignment",
            description=notes,
            source="assignment",
            is_portrait=lesson.course.course_type == "portrait",
        )

    sub = models.AssignmentSubmission.objects.create(
        user=request.user,
        lesson=lesson,
        artwork=artwork,
        notes=notes,
        status="submitted",
    )
    prog, _ = models.LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)
    prog.homework_submitted = True
    prog.save()

    services.log_activity(request.user, "assignment_submitted", f"Submitted assignment for '{lesson.title}'")
    new_ach = services.check_and_award_achievements(request.user)
    return JsonResponse({"ok": True, "submission_id": sub.id, "status": sub.status, "new_achievements": new_ach}, status=201)


# ---------- ARTWORK PORTFOLIO & STUDIO SAVE ----------

@require_http_methods(["GET"])
def api_artworks(request):
    err = _require_auth(request)
    if err:
        return err
    medium_id = request.GET.get("medium_id")
    course_id = request.GET.get("course_id")
    tag = (request.GET.get("tag") or "").strip()
    q = (request.GET.get("q") or "").strip()

    qs = models.Artwork.objects.filter(user=request.user).select_related("medium", "course")
    if medium_id and medium_id != "all":
        qs = qs.filter(medium_id=medium_id)
    if course_id and course_id != "all":
        qs = qs.filter(course_id=course_id)
    if tag and tag != "all":
        qs = qs.filter(category_tag__iexact=tag)
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(medium__name__icontains=q))

    return JsonResponse({
        "artworks": [_serialize_artwork(a) for a in qs],
        "total": qs.count(),
    })


@require_http_methods(["GET", "PATCH", "DELETE"])
def api_artwork_detail(request, artwork_id):
    err = _require_auth(request)
    if err:
        return err
    artwork = get_object_or_404(models.Artwork.objects.select_related("medium", "course"), id=artwork_id, user=request.user)
    if request.method == "GET":
        return JsonResponse({"artwork": _serialize_artwork(artwork, include_feedback=True)})
    if request.method == "PATCH":
        data = _json_body(request)
        for field in ["title", "description", "personal_notes", "category_tag", "difficulty_level"]:
            if field in data:
                setattr(artwork, field, str(data[field]).strip())
        if "is_portrait" in data:
            artwork.is_portrait = bool(data["is_portrait"])
        if "is_professional_project" in data:
            artwork.is_professional_project = bool(data["is_professional_project"])
        if "medium_id" in data and data["medium_id"]:
            artwork.medium_id = int(data["medium_id"])
        artwork.save()
        return JsonResponse({"ok": True, "artwork": _serialize_artwork(artwork, include_feedback=True)})
    # DELETE
    title = artwork.title
    artwork.delete()
    services.log_activity(request.user, "artwork_deleted", f"Removed artwork '{title}'")
    return JsonResponse({"ok": True})


@require_http_methods(["POST"])
def api_artwork_upload(request):
    err = _require_auth(request)
    if err:
        return err

    title = (request.POST.get("title") or "").strip()
    if not title:
        return JsonResponse({"error": "Artwork title is required."}, status=400)

    source = request.POST.get("source") or "upload"
    img_file = request.FILES.get("image")
    data_url = request.POST.get("image_data_url") or ""

    if data_url:
        content, derr = _decode_data_url_image(data_url, prefix="studio")
        if derr:
            return JsonResponse({"error": derr}, status=400)
        img_file = content
    else:
        verr = _validate_uploaded_image(img_file)
        if verr:
            return JsonResponse({"error": verr}, status=400)

    ref_file = request.FILES.get("reference_image")
    if ref_file:
        rerr = _validate_uploaded_image(ref_file)
        if rerr:
            return JsonResponse({"error": f"Reference image error: {rerr}"}, status=400)

    medium = models.ArtMedium.objects.filter(id=request.POST.get("medium_id")).first() if request.POST.get("medium_id") else None
    course = models.Course.objects.filter(id=request.POST.get("course_id")).first() if request.POST.get("course_id") else None
    parent_id = request.POST.get("parent_artwork_id")
    parent_artwork = None
    version_number = 1
    if parent_id:
        parent_artwork = models.Artwork.objects.filter(id=parent_id, user=request.user).first()
        if parent_artwork:
            # Never overwrite previous versions! Always increment version cleanly.
            root = parent_artwork
            while root.parent_artwork_id:
                root = root.parent_artwork
            max_v = models.Artwork.objects.filter(Q(id=root.id) | Q(parent_artwork=root)).count()
            version_number = max(parent_artwork.version_number + 1, max_v + 1)

    metrics = {}
    if request.POST.get("image_metrics"):
        try:
            metrics = json.loads(request.POST.get("image_metrics"))
        except ValueError:
            metrics = {}

    ref_metrics = {}
    if request.POST.get("reference_metrics"):
        try:
            ref_metrics = json.loads(request.POST.get("reference_metrics"))
        except ValueError:
            ref_metrics = {}

    creation_date_str = request.POST.get("creation_date")
    creation_date = timezone.localdate()
    if creation_date_str:
        try:
            creation_date = timezone.datetime.strptime(creation_date_str, "%Y-%m-%d").date()
        except ValueError:
            pass

    artwork = models.Artwork.objects.create(
        user=request.user,
        title=title,
        medium=medium,
        course=course,
        parent_artwork=parent_artwork,
        version_number=version_number,
        image=img_file,
        reference_image=ref_file,
        creation_date=creation_date,
        difficulty_level=request.POST.get("difficulty_level") or "Level 1 – Absolute Beginner",
        category_tag=request.POST.get("category_tag") or "Study",
        description=(request.POST.get("description") or "").strip(),
        personal_notes=(request.POST.get("personal_notes") or "").strip(),
        source=source,
        is_portrait=str(request.POST.get("is_portrait", "")).lower() in ("true", "1", "yes"),
        is_professional_project=str(request.POST.get("is_professional_project", "")).lower() in ("true", "1", "yes"),
        width=int(metrics.get("width") or 0),
        height=int(metrics.get("height") or 0),
        image_metrics=metrics,
    )

    # Optional practice minutes logging from Practice Studio
    minutes = int(request.POST.get("practice_minutes") or 0)
    if minutes > 0:
        models.PracticeSession.objects.create(
            user=request.user,
            medium=medium,
            course=course,
            source="studio" if source == "studio" else "manual",
            duration_minutes=min(600, minutes),
            session_date=creation_date,
            notes=f"Created artwork: {title}",
        )

    # Optionally run AI feedback right away
    fb_obj = None
    if str(request.POST.get("run_ai_feedback", "")).lower() in ("true", "1", "yes"):
        fb = generate_ai_feedback(artwork, metrics, ref_metrics)
        fb_obj = models.ArtworkFeedback.objects.create(
            artwork=artwork,
            feedback_type="ai",
            overall_score=fb["overall_score"],
            summary=fb["summary"],
            drawing_accuracy=fb["drawing_accuracy"],
            proportion_analysis=fb["proportion_analysis"],
            shape_analysis=fb["shape_analysis"],
            shading_analysis=fb["shading_analysis"],
            value_distribution=fb["value_distribution"],
            composition_feedback=fb["composition_feedback"],
            texture_feedback=fb["texture_feedback"],
            strengths=fb["strengths"],
            improvements=fb["improvements"],
            suggested_exercises=fb["suggested_exercises"],
            reference_comparison=fb["reference_comparison"],
            metrics_snapshot=fb["metrics_snapshot"],
            disclaimer=fb["disclaimer"],
        )

    services.log_activity(request.user, "artwork_created", f"Saved artwork '{artwork.title}' v{artwork.version_number} ({source})")
    new_ach = services.check_and_award_achievements(request.user)
    return JsonResponse({
        "ok": True,
        "artwork": _serialize_artwork(artwork, include_feedback=True),
        "ai_feedback": _serialize_feedback(fb_obj) if fb_obj else None,
        "new_achievements": new_ach,
    }, status=201)
