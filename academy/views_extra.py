import calendar
import json
from datetime import date, timedelta

from django.contrib.auth.models import User
from django.db.models import Avg, Count, Q, Sum
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.text import slugify
from django.views.decorators.http import require_http_methods

from . import models, services
from .ai_feedback import generate_ai_feedback
from .pdf_report import build_monthly_report_pdf
from .views import (
    _json_body,
    _require_admin,
    _require_auth,
    _serialize_artwork,
    _serialize_feedback,
    _serialize_user,
    _validate_uploaded_image,
)


# ---------- AI ARTWORK FEEDBACK ----------

@require_http_methods(["POST"])
def api_artwork_ai_feedback(request, artwork_id):
    err = _require_auth(request)
    if err:
        return err
    artwork = get_object_or_404(models.Artwork.objects.select_related("medium"), id=artwork_id, user=request.user)
    data = _json_body(request)
    client_metrics = data.get("image_metrics") or artwork.image_metrics or {}
    ref_metrics = data.get("reference_metrics") or {}
    if client_metrics and client_metrics != artwork.image_metrics:
        artwork.image_metrics = client_metrics
        artwork.save(update_fields=["image_metrics"])

    fb = generate_ai_feedback(artwork, client_metrics, ref_metrics)
    obj = models.ArtworkFeedback.objects.create(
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
    services.log_activity(request.user, "ai_feedback_generated", f"Generated AI-assisted feedback for '{artwork.title}'")
    return JsonResponse({"ok": True, "feedback": _serialize_feedback(obj)}, status=201)


# ---------- ARTWORK COMPARISON ----------

@require_http_methods(["GET", "POST"])
def api_comparisons(request):
    err = _require_auth(request)
    if err:
        return err
    if request.method == "GET":
        comps = models.ArtworkComparison.objects.filter(user=request.user).select_related("artwork_before__medium", "artwork_after__medium")
        return JsonResponse({
            "comparisons": [
                {
                    "id": c.id,
                    "title": c.title,
                    "comparison_type": c.comparison_type,
                    "improvement_notes": c.improvement_notes,
                    "before": _serialize_artwork(c.artwork_before),
                    "after": _serialize_artwork(c.artwork_after),
                    "created_at": c.created_at.isoformat(),
                }
                for c in comps
            ]
        })
    data = _json_body(request)
    before = get_object_or_404(models.Artwork, id=data.get("artwork_before_id"), user=request.user)
    after = get_object_or_404(models.Artwork, id=data.get("artwork_after_id"), user=request.user)
    comp = models.ArtworkComparison.objects.create(
        user=request.user,
        title=(data.get("title") or f"{before.title} vs {after.title}").strip(),
        comparison_type=(data.get("comparison_type") or "First vs Latest").strip(),
        artwork_before=before,
        artwork_after=after,
        improvement_notes=(data.get("improvement_notes") or "").strip(),
    )
    return JsonResponse({
        "ok": True,
        "comparison": {
            "id": comp.id,
            "title": comp.title,
            "comparison_type": comp.comparison_type,
            "improvement_notes": comp.improvement_notes,
            "before": _serialize_artwork(before),
            "after": _serialize_artwork(after),
            "created_at": comp.created_at.isoformat(),
        },
    }, status=201)


@require_http_methods(["DELETE"])
def api_comparison_delete(request, comp_id):
    err = _require_auth(request)
    if err:
        return err
    c = get_object_or_404(models.ArtworkComparison, id=comp_id, user=request.user)
    c.delete()
    return JsonResponse({"ok": True})


# ---------- PROGRESS ANALYTICS & PRACTICE LOGS ----------

@require_http_methods(["GET"])
def api_progress(request):
    err = _require_auth(request)
    if err:
        return err
    user = request.user
    overview = services.compute_overall_progress(user)
    skills = services.compute_student_skills(user)
    today = timezone.localdate()

    # Daily chart (last 14 days)
    daily_series = []
    for i in range(13, -1, -1):
        d = today - timedelta(days=i)
        mins = models.PracticeSession.objects.filter(user=user, session_date=d).aggregate(s=Sum("duration_minutes"))["s"] or 0
        ldone = models.LessonProgress.objects.filter(user=user, status="completed", completed_at__date=d).count()
        arts = models.Artwork.objects.filter(user=user, creation_date=d).count()
        daily_series.append({
            "date": d.isoformat(),
            "label": d.strftime("%b %d"),
            "minutes": mins,
            "lessons": ldone,
            "artworks": arts,
        })

    # Weekly chart (last 8 weeks)
    weekly_series = []
    start_of_this_week = today - timedelta(days=today.weekday())
    for w in range(7, -1, -1):
        ws = start_of_this_week - timedelta(weeks=w)
        we = ws + timedelta(days=6)
        mins = models.PracticeSession.objects.filter(user=user, session_date__gte=ws, session_date__lte=we).aggregate(s=Sum("duration_minutes"))["s"] or 0
        ldone = models.LessonProgress.objects.filter(user=user, status="completed", completed_at__date__gte=ws, completed_at__date__lte=we).count()
        weekly_series.append({
            "label": ws.strftime("%b %d"),
            "hours": round(mins / 60.0, 2),
            "lessons": ldone,
        })

    # Monthly chart (last 6 months)
    monthly_series = []
    for m_off in range(5, -1, -1):
        yr = today.year
        mo = today.month - m_off
        while mo <= 0:
            mo += 12
            yr -= 1
        mins = models.PracticeSession.objects.filter(user=user, session_date__year=yr, session_date__month=mo).aggregate(s=Sum("duration_minutes"))["s"] or 0
        arts = models.Artwork.objects.filter(user=user, creation_date__year=yr, creation_date__month=mo).count()
        ldone = models.LessonProgress.objects.filter(user=user, status="completed", completed_at__year=yr, completed_at__month=mo).count()
        monthly_series.append({
            "label": date(yr, mo, 1).strftime("%b %Y"),
            "hours": round(mins / 60.0, 2),
            "artworks": arts,
            "lessons": ldone,
        })

    # Artwork timeline
    timeline = [
        {
            "id": a.id,
            "title": a.title,
            "date": a.creation_date.isoformat(),
            "medium_name": a.medium.name if a.medium else "General",
            "image_url": a.image.url if a.image else None,
            "difficulty_level": a.difficulty_level,
        }
        for a in models.Artwork.objects.filter(user=user).order_by("-creation_date", "-created_at")[:15]
    ]

    return JsonResponse({
        "overview": overview,
        "skills": skills,
        "daily_series": daily_series,
        "weekly_series": weekly_series,
        "monthly_series": monthly_series,
        "artwork_timeline": timeline,
    })


@require_http_methods(["POST"])
def api_practice_log(request):
    err = _require_auth(request)
    if err:
        return err
    data = _json_body(request)
    minutes = int(data.get("duration_minutes") or 0)
    if minutes < 1 or minutes > 720:
        return JsonResponse({"error": "Practice duration must be between 1 and 720 minutes."}, status=400)
    medium = models.ArtMedium.objects.filter(id=data.get("medium_id")).first() if data.get("medium_id") else None
    s_date = timezone.localdate()
    if data.get("session_date"):
        try:
            s_date = timezone.datetime.strptime(data["session_date"], "%Y-%m-%d").date()
        except ValueError:
            pass
    sess = models.PracticeSession.objects.create(
        user=request.user,
        medium=medium,
        source=data.get("source") or "manual",
        duration_minutes=minutes,
        session_date=s_date,
        notes=(data.get("notes") or "").strip(),
    )
    new_ach = services.check_and_award_achievements(request.user)
    return JsonResponse({"ok": True, "session_id": sess.id, "new_achievements": new_ach}, status=201)


# ---------- SKILL ASSESSMENTS ----------

@require_http_methods(["GET", "POST"])
def api_skills(request):
    err = _require_auth(request)
    if err:
        return err
    if request.method == "GET":
        return JsonResponse({"skills": services.compute_student_skills(request.user)})
    data = _json_body(request)
    entries = data.get("ratings") or {}
    notes = (data.get("notes") or "").strip()
    saved = 0
    for key, val in entries.items():
        if key in models.SKILL_LABELS:
            try:
                score = max(0.0, min(100.0, float(val)))
                models.SkillAssessment.objects.create(
                    user=request.user,
                    skill_key=key,
                    score=score,
                    source="self_assessment",
                    notes=notes,
                )
                saved += 1
            except (TypeError, ValueError):
                continue
    if saved == 0:
        return JsonResponse({"error": "No valid skill ratings submitted."}, status=400)
    services.log_activity(request.user, "skill_assessment", f"Updated {saved} skill assessment scores")
    new_ach = services.check_and_award_achievements(request.user)
    return JsonResponse({"ok": True, "skills": services.compute_student_skills(request.user), "new_achievements": new_ach}, status=201)


# ---------- ART JOURNAL ----------

@require_http_methods(["GET", "POST"])
def api_journal(request):
    err = _require_auth(request)
    if err:
        return err
    if request.method == "GET":
        entries = models.ArtJournalEntry.objects.filter(user=request.user).select_related("medium")
        return JsonResponse({
            "entries": [
                {
                    "id": e.id,
                    "entry_date": e.entry_date.isoformat(),
                    "title": e.title,
                    "learned_today": e.learned_today,
                    "practiced": e.practiced,
                    "difficulties": e.difficulties,
                    "mistakes_made": e.mistakes_made,
                    "improved": e.improved,
                    "next_practice": e.next_practice,
                    "mood": e.mood,
                    "hours_practiced": e.hours_practiced,
                    "medium_id": e.medium_id,
                    "medium_name": e.medium.name if e.medium else None,
                    "created_at": e.created_at.isoformat(),
                }
                for e in entries
            ]
        })
    data = _json_body(request)
    entry_date = timezone.localdate()
    if data.get("entry_date"):
        try:
            entry_date = timezone.datetime.strptime(data["entry_date"], "%Y-%m-%d").date()
        except ValueError:
            pass
    medium = models.ArtMedium.objects.filter(id=data.get("medium_id")).first() if data.get("medium_id") else None
    hours = 0.0
    try:
        hours = max(0.0, min(16.0, float(data.get("hours_practiced") or 0)))
    except (TypeError, ValueError):
        pass
    e = models.ArtJournalEntry.objects.create(
        user=request.user,
        entry_date=entry_date,
        title=(data.get("title") or f"Studio Reflection — {entry_date.isoformat()}").strip(),
        learned_today=(data.get("learned_today") or "").strip(),
        practiced=(data.get("practiced") or "").strip(),
        difficulties=(data.get("difficulties") or "").strip(),
        mistakes_made=(data.get("mistakes_made") or "").strip(),
        improved=(data.get("improved") or "").strip(),
        next_practice=(data.get("next_practice") or "").strip(),
        mood=(data.get("mood") or "Focused").strip(),
        hours_practiced=hours,
        medium=medium,
    )
    if hours > 0:
        models.PracticeSession.objects.create(
            user=request.user,
            medium=medium,
            source="manual",
            duration_minutes=int(round(hours * 60)),
            session_date=entry_date,
            notes=f"Journal entry: {e.title}",
        )
    new_ach = services.check_and_award_achievements(request.user)
    return JsonResponse({"ok": True, "id": e.id, "new_achievements": new_ach}, status=201)


@require_http_methods(["DELETE"])
def api_journal_delete(request, entry_id):
    err = _require_auth(request)
    if err:
        return err
    e = get_object_or_404(models.ArtJournalEntry, id=entry_id, user=request.user)
    e.delete()
    return JsonResponse({"ok": True})


# ---------- DAILY & WEEKLY CHALLENGES ----------

@require_http_methods(["GET"])
def api_challenges(request):
    err = _require_auth(request)
    if err:
        return err
    today = timezone.localdate()
    dailies = list(models.DailyChallenge.objects.filter(challenge_type="daily").select_related("medium"))
    weeklies = list(models.DailyChallenge.objects.filter(challenge_type="weekly").select_related("medium"))
    today_idx = today.toordinal() % len(dailies) if dailies else -1
    week_idx = today.isocalendar()[1] % len(weeklies) if weeklies else -1

    subs_map = {}
    for s in models.ChallengeSubmission.objects.filter(user=request.user).select_related("artwork"):
        subs_map.setdefault(s.challenge_id, []).append({
            "id": s.id,
            "submitted_date": s.submitted_date.isoformat(),
            "notes": s.notes,
            "artwork_url": s.artwork.image.url if (s.artwork and s.artwork.image) else None,
        })

    def ser(ch, is_featured):
        return {
            "id": ch.id,
            "slug": ch.slug,
            "title": ch.title,
            "challenge_type": ch.challenge_type,
            "medium_id": ch.medium_id,
            "medium_name": ch.medium.name if ch.medium else "Any Medium",
            "difficulty": ch.difficulty,
            "target_skill": models.SKILL_LABELS.get(ch.target_skill, ch.target_skill),
            "estimated_minutes": ch.estimated_minutes,
            "description": ch.description,
            "instructions": ch.instructions or [],
            "tips": ch.tips or [],
            "plate_key": ch.plate_key,
            "is_featured_now": is_featured,
            "submissions": subs_map.get(ch.id, []),
            "completed": ch.id in subs_map,
        }

    return JsonResponse({
        "daily": [ser(c, i == today_idx) for i, c in enumerate(dailies)],
        "weekly": [ser(c, i == week_idx) for i, c in enumerate(weeklies)],
    })


@require_http_methods(["POST"])
def api_challenge_submit(request, challenge_id):
    err = _require_auth(request)
    if err:
        return err
    ch = get_object_or_404(models.DailyChallenge, id=challenge_id)
    notes = (request.POST.get("notes") or "").strip()
    artwork = None
    if "image" in request.FILES:
        f = request.FILES["image"]
        verr = _validate_uploaded_image(f)
        if verr:
            return JsonResponse({"error": verr}, status=400)
        artwork = models.Artwork.objects.create(
            user=request.user,
            title=f"Challenge: {ch.title}",
            medium=ch.medium,
            image=f,
            difficulty_level=ch.difficulty,
            category_tag="Challenge",
            description=notes,
            source="challenge",
        )
    sub = models.ChallengeSubmission.objects.create(
        user=request.user,
        challenge=ch,
        artwork=artwork,
        notes=notes,
        submitted_date=timezone.localdate(),
    )
    models.PracticeSession.objects.create(
        user=request.user,
        medium=ch.medium,
        source="challenge",
        duration_minutes=ch.estimated_minutes,
        session_date=timezone.localdate(),
        notes=f"Completed challenge: {ch.title}",
    )
    new_ach = services.check_and_award_achievements(request.user)
    return JsonResponse({"ok": True, "submission_id": sub.id, "new_achievements": new_ach}, status=201)


# ---------- MATERIALS GUIDE & ART HISTORY ----------

@require_http_methods(["GET"])
def api_materials(request):
    cat = (request.GET.get("category") or "").strip()
    q = (request.GET.get("q") or "").strip()
    qs = models.MaterialGuide.objects.all()
    if cat and cat != "all":
        qs = qs.filter(category__iexact=cat)
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q) | Q(category__icontains=q))
    cats = list(models.MaterialGuide.objects.values_list("category", flat=True).distinct().order_by("category"))
    return JsonResponse({
        "categories": cats,
        "materials": [
            {
                "id": m.id,
                "slug": m.slug,
                "category": m.category,
                "name": m.name,
                "description": m.description,
                "how_to_use": m.how_to_use,
                "beginner_recommendation": m.beginner_recommendation,
                "maintenance": m.maintenance,
                "common_mistakes": m.common_mistakes or [],
                "specs": m.specs or [],
                "plate_key": m.plate_key,
            }
            for m in qs
        ],
    })


@require_http_methods(["GET"])
def api_history(request):
    entry_type = (request.GET.get("type") or "").strip()
    q = (request.GET.get("q") or "").strip()
    qs = models.ArtHistoryEntry.objects.all()
    if entry_type and entry_type != "all":
        qs = qs.filter(entry_type=entry_type)
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(summary__icontains=q) | Q(region__icontains=q) | Q(period__icontains=q))
    return JsonResponse({
        "entries": [
            {
                "id": h.id,
                "slug": h.slug,
                "entry_type": h.entry_type,
                "title": h.title,
                "period": h.period,
                "region": h.region,
                "summary": h.summary,
                "educational_notes": h.educational_notes,
                "key_characteristics": h.key_characteristics or [],
                "notable_works": h.notable_works or [],
                "plate_key": h.plate_key,
            }
            for h in qs
        ]
    })


# ---------- MONTHLY REPORTS (PREVIEW + REAL PDF) ----------

def _build_monthly_report_data(user, year: int, month: int):
    profile = services.get_or_create_profile(user)
    overview = services.compute_overall_progress(user)
    skills = services.compute_student_skills(user)

    lessons_month = models.LessonProgress.objects.filter(
        user=user, status="completed", completed_at__year=year, completed_at__month=month
    ).select_related("lesson__course")
    practice_mins_month = models.PracticeSession.objects.filter(
        user=user, session_date__year=year, session_date__month=month
    ).aggregate(s=Sum("duration_minutes"))["s"] or 0
    artworks_month = models.Artwork.objects.filter(
        user=user, creation_date__year=year, creation_date__month=month
    ).count()
    journal_month = models.ArtJournalEntry.objects.filter(
        user=user, entry_date__year=year, entry_date__month=month
    ).count()

    weak_sorted = sorted(skills, key=lambda s: s["score"])[:4]
    weak_areas = [f"{s['label']} ({s['score']:.0f}%)" for s in weak_sorted]
    improved = [s for s in skills if s["delta"] > 0]
    active_mediums = [m for m in overview["medium_progress"] if m["progress_pct"] > 0 or m["artworks_count"] > 0]

    rec = models.MonthlyReportRecord.objects.filter(user=user, year=year, month=month).first()
    month_label = f"{calendar.month_name[month]} {year}"
    return {
        "year": year,
        "month": month,
        "month_label": month_label,
        "student_name": profile.display_name or user.username,
        "overall_progress_pct": overview["overall_progress_pct"],
        "current_level": overview["current_level"],
        "courses_completed": overview["courses_completed"],
        "lessons_completed_month": lessons_month.count(),
        "practice_hours_month": round(practice_mins_month / 60.0, 2),
        "artworks_created_month": artworks_month,
        "journal_entries_month": journal_month,
        "streak_days": overview["streak_current"],
        "skills": skills,
        "skills_improved": improved,
        "weak_areas": weak_areas,
        "active_mediums": active_mediums,
        "next_month_goals": rec.goals_text if rec else "",
        "completed_lessons_list": [
            {"title": lp.lesson.title, "course": lp.lesson.course.title}
            for lp in lessons_month[:12]
        ],
    }


@require_http_methods(["GET", "POST"])
def api_monthly_report(request):
    err = _require_auth(request)
    if err:
        return err
    today = timezone.localdate()
    if request.method == "POST":
        data = _json_body(request)
        year = int(data.get("year") or today.year)
        month = max(1, min(12, int(data.get("month") or today.month)))
        goals = (data.get("next_month_goals") or "").strip()
        report = _build_monthly_report_data(request.user, year, month)
        report["next_month_goals"] = goals
        models.MonthlyReportRecord.objects.update_or_create(
            user=request.user,
            year=year,
            month=month,
            defaults={"goals_text": goals, "summary_snapshot": report},
        )
        return JsonResponse({"ok": True, "report": report})

    year = int(request.GET.get("year") or today.year)
    month = max(1, min(12, int(request.GET.get("month") or today.month)))
    return JsonResponse({"report": _build_monthly_report_data(request.user, year, month)})


@require_http_methods(["GET"])
def api_monthly_report_pdf(request):
    err = _require_auth(request)
    if err:
        return err
    today = timezone.localdate()
    year = int(request.GET.get("year") or today.year)
    month = max(1, min(12, int(request.GET.get("month") or today.month)))
    data = _build_monthly_report_data(request.user, year, month)
    pdf_bytes = build_monthly_report_pdf(data)
    filename = f"ARTVERSE_Report_{year}_{month:02d}.pdf"
    resp = HttpResponse(pdf_bytes, content_type="application/pdf")
    resp["Content-Disposition"] = f'attachment; filename="{filename}"'
    return resp


# ---------- PROFILE & SETTINGS ----------

@require_http_methods(["GET", "PATCH", "POST"])
def api_profile(request):
    err = _require_auth(request)
    if err:
        return err
    profile = services.get_or_create_profile(request.user)
    if request.method == "GET":
        return JsonResponse({
            "user": _serialize_user(request.user),
            "progress": services.compute_overall_progress(request.user),
        })
    if request.content_type and "multipart/form-data" in request.content_type:
        if "avatar" in request.FILES:
            verr = _validate_uploaded_image(request.FILES["avatar"])
            if verr:
                return JsonResponse({"error": verr}, status=400)
            profile.avatar = request.FILES["avatar"]
            profile.save()
        return JsonResponse({"ok": True, "user": _serialize_user(request.user)})

    data = _json_body(request)
    if "display_name" in data:
        profile.display_name = str(data["display_name"]).strip()[:120]
    if "bio" in data:
        profile.bio = str(data["bio"]).strip()
    if "theme" in data and data["theme"] in ("light", "dark"):
        profile.theme = data["theme"]
    if "experience_level" in data:
        profile.experience_level = str(data["experience_level"]).strip()[:60]
    if "daily_goal_minutes" in data:
        profile.daily_goal_minutes = max(5, min(480, int(data["daily_goal_minutes"])))
    if "weekly_goal_hours" in data:
        profile.weekly_goal_hours = max(0.5, min(80.0, float(data["weekly_goal_hours"])))
    if "weekly_goal_artworks" in data:
        profile.weekly_goal_artworks = max(1, min(50, int(data["weekly_goal_artworks"])))
    if "focus_skills" in data and isinstance(data["focus_skills"], list):
        profile.focus_skills = [k for k in data["focus_skills"] if k in models.SKILL_LABELS]
    if "email_reminders" in data:
        profile.email_reminders = bool(data["email_reminders"])
    if "selected_medium_ids" in data and isinstance(data["selected_medium_ids"], list):
        profile.selected_mediums.set(models.ArtMedium.objects.filter(id__in=data["selected_medium_ids"]))
    profile.save()
    return JsonResponse({"ok": True, "user": _serialize_user(request.user)})


# ---------- ADMIN DASHBOARD ----------

@require_http_methods(["GET"])
def api_admin_overview(request):
    err = _require_admin(request)
    if err:
        return err
    students = []
    for u in User.objects.order_by("-date_joined")[:50]:
        prof = services.get_or_create_profile(u)
        students.append({
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "display_name": prof.display_name or u.username,
            "role": "admin" if (u.is_staff or prof.role == "admin") else "student",
            "lessons_completed": models.LessonProgress.objects.filter(user=u, status="completed").count(),
            "artworks_count": models.Artwork.objects.filter(user=u).count(),
            "date_joined": u.date_joined.date().isoformat(),
        })

    submissions = [
        {
            "id": s.id,
            "student_name": s.user.username,
            "lesson_id": s.lesson_id,
            "lesson_title": s.lesson.title,
            "course_title": s.lesson.course.title,
            "artwork_id": s.artwork_id,
            "artwork_url": s.artwork.image.url if (s.artwork and s.artwork.image) else None,
            "notes": s.notes,
            "status": s.status,
            "teacher_feedback": s.teacher_feedback,
            "teacher_grade": s.teacher_grade,
            "submitted_at": s.submitted_at.isoformat(),
        }
        for s in models.AssignmentSubmission.objects.select_related("user", "lesson__course", "artwork").order_by("-submitted_at")[:40]
    ]

    logs = [
        {
            "id": l.id,
            "user": l.user.username if l.user else "System",
            "action": l.action,
            "detail": l.detail,
            "created_at": l.created_at.isoformat(),
        }
        for l in models.ActivityLog.objects.select_related("user").order_by("-created_at")[:30]
    ]

    return JsonResponse({
        "stats": {
            "total_students": User.objects.count(),
            "total_mediums": models.ArtMedium.objects.count(),
            "total_courses": models.Course.objects.count(),
            "total_lessons": models.Lesson.objects.count(),
            "total_artworks": models.Artwork.objects.count(),
            "pending_submissions": models.AssignmentSubmission.objects.filter(status="submitted").count(),
        },
        "students": students,
        "submissions": submissions,
        "activity_logs": logs,
        "categories": list(models.ArtCategory.objects.values("id", "slug", "name", "section")),
        "courses": list(models.Course.objects.values("id", "slug", "title", "course_type", "is_published")),
    })


@require_http_methods(["POST"])
def api_admin_create_medium(request):
    err = _require_admin(request)
    if err:
        return err
    data = _json_body(request)
    name = (data.get("name") or "").strip()
    cat_id = data.get("category_id")
    if not name or not cat_id:
        return JsonResponse({"error": "Medium name and category are required."}, status=400)
    cat = get_object_or_404(models.ArtCategory, id=cat_id)
    slug = slugify(name) or f"medium-{int(timezone.now().timestamp())}"
    if models.ArtMedium.objects.filter(slug=slug).exists():
        slug = f"{slug}-{models.ArtMedium.objects.count() + 1}"
    m = models.ArtMedium.objects.create(
        slug=slug,
        name=name,
        category=cat,
        summary=(data.get("summary") or f"Structured studio curriculum for {name}.").strip(),
        starter_tools=data.get("starter_tools") or ["Sketchbook", "Primary medium starter set"],
        plate_key=data.get("plate_key") or "graphite_basics",
        is_custom=True,
    )
    services.log_activity(request.user, "admin_medium_created", f"Added new art medium: {m.name}")
    return JsonResponse({"ok": True, "medium": {"id": m.id, "slug": m.slug, "name": m.name, "category": cat.name}}, status=201)


@require_http_methods(["POST"])
def api_admin_create_course(request):
    err = _require_admin(request)
    if err:
        return err
    data = _json_body(request)
    title = (data.get("title") or "").strip()
    if not title:
        return JsonResponse({"error": "Course title is required."}, status=400)
    slug = slugify(title)
    if models.Course.objects.filter(slug=slug).exists():
        slug = f"{slug}-{models.Course.objects.count() + 1}"
    cat = models.ArtCategory.objects.filter(id=data.get("category_id")).first() if data.get("category_id") else None
    medium = models.ArtMedium.objects.filter(id=data.get("medium_id")).first() if data.get("medium_id") else None
    course = models.Course.objects.create(
        slug=slug,
        title=title,
        subtitle=(data.get("subtitle") or "Complete beginner to professional mastery").strip(),
        course_type=data.get("course_type") or "medium",
        category=cat,
        medium=medium,
        description=(data.get("description") or f"Progressive seven-level academy course covering {title}.").strip(),
        plate_key=data.get("plate_key") or "graphite_basics",
        estimated_hours=int(data.get("estimated_hours") or 40),
        is_published=True,
    )
    # Create all 7 progressive levels automatically so course is ready immediately
    level_names = [
        (1, "Absolute Beginner", "Materials, tools, posture, and essential introductory exercises."),
        (2, "Basic Skills", "Stroke control, simple shapes, and foundational compositions."),
        (3, "Foundation", "Proportions, accuracy, values, and core medium techniques."),
        (4, "Intermediate", "Complete artworks with stronger observation and technical control."),
        (5, "Advanced", "Complex compositions, realism, and advanced expressive applications."),
        (6, "Expert", "Exhibition-ready detailed works demonstrating fluent command."),
        (7, "Professional Mastery", "Original body of work, artistic voice, and curated portfolio."),
    ]
    for num, ltitle, lsum in level_names:
        lvl = models.CourseLevel.objects.create(
            course=course, level_number=num, title=ltitle, summary=lsum,
            final_project_title=f"{title} — Level {num} Capstone",
            final_project_brief=f"Create an original piece demonstrating {ltitle} competencies.",
        )
        models.Module.objects.create(level=lvl, title=f"Module {num}.1: Core Practice", description=lsum, order=1)

    services.log_activity(request.user, "admin_course_created", f"Created course: {course.title}")
    return JsonResponse({"ok": True, "course": {"id": course.id, "slug": course.slug, "title": course.title}}, status=201)


@require_http_methods(["POST"])
def api_admin_create_lesson(request):
    err = _require_admin(request)
    if err:
        return err
    course_id = request.POST.get("course_id")
    title = (request.POST.get("title") or "").strip()
    if not course_id or not title:
        return JsonResponse({"error": "Course and lesson title are required."}, status=400)
    course = get_object_or_404(models.Course, id=course_id)
    level_num = int(request.POST.get("level_number") or 1)
    lvl = course.levels.filter(level_number=level_num).first() or course.levels.first()
    if not lvl:
        return JsonResponse({"error": "Course has no levels configured."}, status=400)
    mod = lvl.modules.first() or models.Module.objects.create(level=lvl, title=f"Module {lvl.level_number}.1", order=1)

    global_order = (course.lessons.count()) + 1
    slug = slugify(title) or f"lesson-{global_order}"
    if models.Lesson.objects.filter(course=course, slug=slug).exists():
        slug = f"{slug}-{global_order}"

    ref_img = request.FILES.get("reference_image")
    if ref_img:
        verr = _validate_uploaded_image(ref_img)
        if verr:
            return JsonResponse({"error": verr}, status=400)

    demo_img = request.FILES.get("demo_image")
    if demo_img:
        verr = _validate_uploaded_image(demo_img)
        if verr:
            return JsonResponse({"error": verr}, status=400)

    lesson = models.Lesson.objects.create(
        module=mod,
        course=course,
        order_in_module=mod.lessons.count() + 1,
        global_order=global_order,
        slug=slug,
        title=title,
        difficulty_level=f"Level {lvl.level_number} – {lvl.title}",
        estimated_minutes=int(request.POST.get("estimated_minutes") or 35),
        learning_objectives=[x.strip() for x in (request.POST.get("objectives") or "").splitlines() if x.strip()] or [f"Master key techniques in {title}"],
        materials_required=[x.strip() for x in (request.POST.get("materials") or "").splitlines() if x.strip()] or ["Sketchbook", "Primary tool set"],
        technique_explanation=(request.POST.get("technique_explanation") or "").strip(),
        demo_video_url=(request.POST.get("demo_video_url") or "").strip(),
        reference_image=ref_img,
        demo_image=demo_img,
        reference_plate_key=course.plate_key,
        demo_plate_key="shading_sphere",
        step_by_step=[{"step": 1, "title": "Setup & Observation", "detail": "Prepare your surface and measure primary shapes lightly."}],
        practice_exercises=["Complete a timed 15-minute warm-up study focused on the lesson technique."],
        homework_assignment={"title": f"Homework: {title}", "brief": "Upload your finished study for instructor review.", "minutes": 45},
    )
    services.log_activity(request.user, "admin_lesson_created", f"Added lesson '{lesson.title}' to {course.title}")
    return JsonResponse({"ok": True, "lesson_id": lesson.id, "title": lesson.title}, status=201)


@require_http_methods(["POST"])
def api_admin_review_submission(request, submission_id):
    err = _require_admin(request)
    if err:
        return err
    sub = get_object_or_404(models.AssignmentSubmission.objects.select_related("artwork", "lesson"), id=submission_id)
    data = _json_body(request)
    feedback_text = (data.get("teacher_feedback") or "").strip()
    status = data.get("status") if data.get("status") in ("reviewed", "needs_revision") else "reviewed"
    grade = data.get("teacher_grade")
    if grade is not None and grade != "":
        grade = max(0, min(100, int(grade)))
    else:
        grade = None

    sub.teacher_feedback = feedback_text
    sub.teacher_grade = grade
    sub.status = status
    sub.reviewed_by = request.user
    sub.reviewed_at = timezone.now()
    sub.save()

    # Also mirror as a clearly labeled Verified Teacher Assessment on the artwork!
    if sub.artwork:
        models.ArtworkFeedback.objects.create(
            artwork=sub.artwork,
            feedback_type="teacher",
            author=request.user,
            overall_score=float(grade) if grade is not None else None,
            summary=feedback_text,
            disclaimer="Verified assessment written directly by an ARTVERSE Academy instructor.",
        )

    services.log_activity(request.user, "admin_submission_reviewed", f"Reviewed {sub.user.username}'s submission for '{sub.lesson.title}'")
    return JsonResponse({"ok": True, "submission_id": sub.id, "status": sub.status})
