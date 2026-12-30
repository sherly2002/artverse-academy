"""
Business logic & real database-backed analytics for ARTVERSE.
Every percentage, streak, skill score, recommendation, and achievement is
calculated exclusively from genuine student records in the database.
"""
from datetime import timedelta
from django.db.models import Count, Sum, Q
from django.utils import timezone
from . import models


def log_activity(user, action: str, detail: str = ""):
    try:
        models.ActivityLog.objects.create(user=user if (user and user.is_authenticated) else None, action=action, detail=detail)
    except Exception:
        pass


def get_or_create_profile(user):
    profile, _ = models.StudentProfile.objects.get_or_create(
        user=user,
        defaults={
            "display_name": user.get_full_name() or user.username,
            "role": "admin" if user.is_staff else "student",
        },
    )
    return profile


def compute_streak(user):
    """Computes current consecutive day streak and longest streak from real activity dates."""
    active_dates = set()
    for d in models.PracticeSession.objects.filter(user=user).values_list("session_date", flat=True).distinct():
        active_dates.add(d)
    for dt in models.LessonProgress.objects.filter(user=user, completed_at__isnull=False).values_list("completed_at", flat=True):
        active_dates.add(timezone.localtime(dt).date())
    for d in models.Artwork.objects.filter(user=user).values_list("creation_date", flat=True).distinct():
        active_dates.add(d)
    for d in models.ChallengeSubmission.objects.filter(user=user).values_list("submitted_date", flat=True).distinct():
        active_dates.add(d)
    for d in models.ArtJournalEntry.objects.filter(user=user).values_list("entry_date", flat=True).distinct():
        active_dates.add(d)

    if not active_dates:
        return 0, 0

    today = timezone.localdate()
    current = 0
    cursor = today
    if cursor not in active_dates:
        cursor = today - timedelta(days=1)
    while cursor in active_dates:
        current += 1
        cursor -= timedelta(days=1)

    sorted_dates = sorted(active_dates)
    longest = 1
    run = 1
    for i in range(1, len(sorted_dates)):
        if (sorted_dates[i] - sorted_dates[i - 1]).days == 1:
            run += 1
            longest = max(longest, run)
        else:
            run = 1
    return current, longest


def compute_student_skills(user):
    """Returns all 13 canonical skills with latest verified/assessed scores and history."""
    records = models.SkillAssessment.objects.filter(user=user).order_by("assessed_at")
    by_skill = {k: [] for k in models.SKILL_KEYS}
    for rec in records:
        if rec.skill_key in by_skill:
            by_skill[rec.skill_key].append({
                "score": round(float(rec.score), 1),
                "source": rec.source,
                "date": timezone.localtime(rec.assessed_at).date().isoformat(),
                "notes": rec.notes,
            })

    out = []
    for key, label in models.SKILL_CHOICES:
        hist = by_skill[key]
        latest = hist[-1]["score"] if hist else 0.0
        delta = round(latest - hist[0]["score"], 1) if len(hist) >= 2 else 0.0
        out.append({
            "key": key,
            "label": label,
            "score": latest,
            "delta": delta,
            "assessments": len(hist),
            "history": hist[-12:],
        })
    return out


def compute_level_label(overall_pct: float, completed_lessons: int, artworks_count: int) -> str:
    if overall_pct >= 88 and completed_lessons >= 30:
        return "Level 7 – Professional Mastery"
    if overall_pct >= 72:
        return "Level 6 – Expert"
    if overall_pct >= 55:
        return "Level 5 – Advanced"
    if overall_pct >= 38:
        return "Level 4 – Intermediate"
    if overall_pct >= 20:
        return "Level 3 – Foundation"
    if completed_lessons >= 1 or artworks_count >= 1:
        return "Level 2 – Basic Skills"
    return "Level 1 – Absolute Beginner"


def compute_overall_progress(user):
    """Real database-backed calculation of student progress across the academy."""
    published_courses = models.Course.objects.filter(is_published=True)
    total_courses = published_courses.count()
    total_lessons = models.Lesson.objects.filter(course__is_published=True).count()
    completed_lesson_ids = set(
        models.LessonProgress.objects.filter(user=user, status="completed").values_list("lesson_id", flat=True)
    )
    lessons_completed = len(completed_lesson_ids)
    lessons_pending = max(0, total_lessons - lessons_completed)

    # Enrolled courses progress (falls back to all courses with progress or featured)
    enrolled_ids = set(models.CourseEnrollment.objects.filter(user=user).values_list("course_id", flat=True))
    courses_completed = 0
    per_course = []
    for c in published_courses.select_related("medium", "category"):
        c_lesson_ids = list(c.lessons.values_list("id", flat=True))
        c_total = len(c_lesson_ids)
        c_done = sum(1 for lid in c_lesson_ids if lid in completed_lesson_ids)
        pct = round((c_done / c_total) * 100.0, 1) if c_total else 0.0
        if c_total > 0 and c_done >= c_total:
            courses_completed += 1
        if c.id in enrolled_ids or c_done > 0:
            per_course.append({
                "id": c.id,
                "slug": c.slug,
                "title": c.title,
                "course_type": c.course_type,
                "plate_key": c.plate_key,
                "medium_name": c.medium.name if c.medium else None,
                "completed_lessons": c_done,
                "total_lessons": c_total,
                "progress_pct": pct,
                "enrolled": c.id in enrolled_ids,
            })

    # Medium-wise progress (every medium with a course calculated independently)
    medium_progress = []
    mediums = models.ArtMedium.objects.select_related("category").all()
    for m in mediums:
        m_lessons = list(models.Lesson.objects.filter(course__medium=m, course__is_published=True).values_list("id", flat=True))
        m_total = len(m_lessons)
        m_done = sum(1 for lid in m_lessons if lid in completed_lesson_ids)
        m_pct = round((m_done / m_total) * 100.0, 1) if m_total else 0.0
        art_cnt = models.Artwork.objects.filter(user=user, medium=m).count()
        medium_progress.append({
            "id": m.id,
            "slug": m.slug,
            "name": m.name,
            "category": m.category.name,
            "completed_lessons": m_done,
            "total_lessons": m_total,
            "progress_pct": m_pct,
            "artworks_count": art_cnt,
        })

    # Overall percentage: based on enrolled courses if any, else active platform lessons
    if enrolled_ids:
        enrolled_total = models.Lesson.objects.filter(course_id__in=enrolled_ids, course__is_published=True).count()
        enrolled_done = models.LessonProgress.objects.filter(
            user=user, status="completed", lesson__course_id__in=enrolled_ids
        ).count()
        overall_pct = round((enrolled_done / enrolled_total) * 100.0, 1) if enrolled_total else 0.0
    else:
        overall_pct = round((lessons_completed / total_lessons) * 100.0, 1) if total_lessons else 0.0

    # Practice hours & assignments
    total_minutes = models.PracticeSession.objects.filter(user=user).aggregate(s=Sum("duration_minutes"))["s"] or 0
    total_hours = round(total_minutes / 60.0, 2)
    today = timezone.localdate()
    today_minutes = models.PracticeSession.objects.filter(user=user, session_date=today).aggregate(s=Sum("duration_minutes"))["s"] or 0
    week_start = today - timedelta(days=today.weekday())
    week_minutes = models.PracticeSession.objects.filter(user=user, session_date__gte=week_start).aggregate(s=Sum("duration_minutes"))["s"] or 0
    week_artworks = models.Artwork.objects.filter(user=user, creation_date__gte=week_start).count()

    total_artworks = models.Artwork.objects.filter(user=user).count()
    assignments_submitted = models.AssignmentSubmission.objects.filter(user=user).count()
    assignment_pct = round((assignments_submitted / max(1, lessons_completed)) * 100.0, 1) if lessons_completed else 0.0
    assignment_pct = min(100.0, assignment_pct)

    streak_current, streak_longest = compute_streak(user)
    current_level = compute_level_label(overall_pct, lessons_completed, total_artworks)

    return {
        "overall_progress_pct": overall_pct,
        "current_level": current_level,
        "total_courses": total_courses,
        "enrolled_courses": len(enrolled_ids),
        "courses_completed": courses_completed,
        "total_lessons": total_lessons,
        "lessons_completed": lessons_completed,
        "lessons_pending": lessons_pending,
        "total_practice_minutes": total_minutes,
        "total_practice_hours": total_hours,
        "today_practice_minutes": today_minutes,
        "week_practice_hours": round(week_minutes / 60.0, 2),
        "week_artworks": week_artworks,
        "total_artworks": total_artworks,
        "assignments_submitted": assignments_submitted,
        "assignment_completion_pct": assignment_pct,
        "streak_current": streak_current,
        "streak_longest": streak_longest,
        "course_progress": per_course,
        "medium_progress": medium_progress,
    }


def check_and_award_achievements(user):
    """Checks all achievement rules against real DB records and awards any newly unlocked badges."""
    existing = set(models.UserAchievement.objects.filter(user=user).values_list("achievement__key", flat=True))
    newly_unlocked = []

    artworks_qs = models.Artwork.objects.filter(user=user)
    total_artworks = artworks_qs.count()
    completed_lessons = models.LessonProgress.objects.filter(user=user, status="completed").count()
    streak_current, streak_longest = compute_streak(user)
    best_streak = max(streak_current, streak_longest)

    # Completed course check
    any_course_done = False
    for c in models.Course.objects.filter(is_published=True):
        c_total = c.lessons.count()
        if c_total > 0:
            c_done = models.LessonProgress.objects.filter(user=user, lesson__course=c, status="completed").count()
            if c_done >= c_total:
                any_course_done = True
                break

    has_portrait = artworks_qs.filter(Q(is_portrait=True) | Q(title__icontains="portrait") | Q(course__course_type="portrait")).exists()
    has_charcoal = artworks_qs.filter(medium__slug__icontains="charcoal").exists()
    has_watercolor = artworks_qs.filter(medium__slug__icontains="watercolor").exists()
    has_pro_project = artworks_qs.filter(Q(is_professional_project=True) | Q(difficulty_level__icontains="Level 7") | Q(difficulty_level__icontains="Level 6")).exists()

    skills = compute_student_skills(user)
    has_advanced_skill = any(s["score"] >= 80 for s in skills)
    distinct_mediums_in_portfolio = artworks_qs.exclude(medium__isnull=True).values("medium_id").distinct().count()

    checks = {
        "first_artwork": total_artworks >= 1,
        "first_lesson": completed_lessons >= 1,
        "first_course": any_course_done,
        "streak_7": best_streak >= 7,
        "streak_30": best_streak >= 30,
        "first_portrait": has_portrait,
        "first_charcoal": has_charcoal,
        "first_watercolor": has_watercolor,
        "first_pro_project": has_pro_project,
        "advanced_skill": has_advanced_skill,
        "portfolio_complete": total_artworks >= 10 and distinct_mediums_in_portfolio >= 3,
    }

    for key, met in checks.items():
        if met and key not in existing:
            ach = models.Achievement.objects.filter(key=key).first()
            if ach:
                models.UserAchievement.objects.get_or_create(user=user, achievement=ach)
                newly_unlocked.append({"key": ach.key, "title": ach.title, "description": ach.description})
                log_activity(user, "achievement_unlocked", f"Unlocked achievement: {ach.title}")
    return newly_unlocked


def get_lesson_lock_state(user, course):
    """
    Returns dict mapping lesson_id -> {"status": "locked"|"available"|"in_progress"|"completed", "progress": obj|None}
    Sequential rule: Lesson 1 is always available. Lesson N unlocks when Lesson N-1 is completed.
    Previously completed lessons are always revisitable.
    """
    lessons = list(course.lessons.order_by("global_order", "id"))
    progress_map = {
        p.lesson_id: p
        for p in models.LessonProgress.objects.filter(user=user, lesson__course=course)
    }
    state = {}
    prev_completed = True
    for lesson in lessons:
        p = progress_map.get(lesson.id)
        if p and p.status == "completed":
            status = "completed"
            prev_completed = True
        elif p and prev_completed:
            status = "in_progress"
            prev_completed = False
        elif prev_completed:
            status = "available"
            prev_completed = False
        else:
            status = "locked"
            prev_completed = False
        state[lesson.id] = {"status": status, "progress": p}
    return state


def get_personalized_recommendations(user):
    """Adaptive learning path recommender based on selected mediums, weak skills, and progress."""
    profile = get_or_create_profile(user)
    selected_medium_ids = set(profile.selected_mediums.values_list("id", flat=True))
    skills = compute_student_skills(user)
    weak_skills = sorted(skills, key=lambda s: (s["score"], -s["assessments"]))[:3]
    weak_keys = [s["key"] for s in weak_skills]

    completed_ids = set(
        models.LessonProgress.objects.filter(user=user, status="completed").values_list("lesson_id", flat=True)
    )
    enrolled_ids = list(
        models.CourseEnrollment.objects.filter(user=user).order_by("-last_accessed_at").values_list("course_id", flat=True)
    )

    candidate_courses = []
    if enrolled_ids:
        candidate_courses.extend(list(models.Course.objects.filter(id__in=enrolled_ids, is_published=True)))
    if selected_medium_ids:
        for c in models.Course.objects.filter(medium_id__in=selected_medium_ids, is_published=True):
            if c not in candidate_courses:
                candidate_courses.append(c)
    # Always keep Art Fundamentals in rotation if unfinished
    fund = models.Course.objects.filter(course_type="foundation", is_published=True).first()
    if fund and fund not in candidate_courses:
        candidate_courses.insert(0, fund)
    if len(candidate_courses) < 3:
        for c in models.Course.objects.filter(is_featured=True, is_published=True)[:4]:
            if c not in candidate_courses:
                candidate_courses.append(c)

    next_lessons = []
    for c in candidate_courses[:6]:
        nxt = c.lessons.exclude(id__in=completed_ids).order_by("global_order").first()
        if nxt:
            reason = "Enrolled course continuation" if c.id in enrolled_ids else (
                "Matches your selected medium" if c.medium_id in selected_medium_ids else "Recommended foundation step"
            )
            if any(k in (nxt.primary_skills or []) for k in weak_keys):
                matched = [models.SKILL_LABELS.get(k, k) for k in (nxt.primary_skills or []) if k in weak_keys]
                reason = f"Targets growth skill: {', '.join(matched[:2])}"
            next_lessons.append({
                "lesson_id": nxt.id,
                "lesson_title": nxt.title,
                "course_slug": c.slug,
                "course_title": c.title,
                "difficulty_level": nxt.difficulty_level,
                "estimated_minutes": nxt.estimated_minutes,
                "plate_key": nxt.reference_plate_key,
                "reason": reason,
            })

    # Recommend challenges aligned to weakest skills
    suggested_challenges = []
    for ch in models.DailyChallenge.objects.filter(target_skill__in=weak_keys)[:3]:
        suggested_challenges.append({
            "id": ch.id,
            "title": ch.title,
            "challenge_type": ch.challenge_type,
            "target_skill": models.SKILL_LABELS.get(ch.target_skill, ch.target_skill),
            "estimated_minutes": ch.estimated_minutes,
        })

    return {
        "next_lessons": next_lessons[:4],
        "weak_skills": weak_skills,
        "suggested_challenges": suggested_challenges,
    }
