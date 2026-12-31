import json
import os

from django.conf import settings
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from . import models, services
from .step_evaluator import evaluate_step_submission, get_step_lock_state, parse_youtube_embed_url, youtube_search_url
from .views import _json_body, _require_admin, _require_auth, _validate_uploaded_image


def _validate_uploaded_document(uploaded_file):
    if not uploaded_file:
        return None
    ext = os.path.splitext(uploaded_file.name or "")[1].lower()
    if ext not in settings.ARTVERSE_ALLOWED_DOC_EXTS:
        return f"Unsupported document format '{ext}'. Allowed: PDF, DOC, DOCX, TXT, MD, CSV, ZIP, PNG, JPG, WebP."
    if uploaded_file.size > settings.ARTVERSE_MAX_UPLOAD_BYTES:
        return "Document exceeds maximum allowed size of 15 MB."
    return None


def _serialize_submission(s):
    return {
        "id": s.id,
        "version": s.version,
        "answer_text": s.answer_text,
        "image_url": s.image.url if s.image else None,
        "document_url": s.document.url if s.document else None,
        "document_name": s.document_name or (os.path.basename(s.document.name) if s.document else ""),
        "status": s.status,
        "ai_score": s.ai_score,
        "ai_feedback": s.ai_feedback or {},
        "teacher_score": s.teacher_score,
        "teacher_feedback": s.teacher_feedback,
        "reviewed_by_name": (
            s.reviewed_by.profile.display_name
            if (s.reviewed_by and hasattr(s.reviewed_by, "profile"))
            else (s.reviewed_by.username if s.reviewed_by else None)
        ),
        "reviewed_at": s.reviewed_at.isoformat() if s.reviewed_at else None,
        "submitted_at": s.submitted_at.isoformat(),
    }


def _serialize_step(st, lock_info):
    latest = lock_info.get("latest_submission")
    return {
        "id": st.id,
        "step_order": st.step_order,
        "title": st.title,
        "explanation_ta": st.explanation_ta,
        "english_terms": st.english_terms or [],
        "plate_key": st.plate_key,
        "image_url": st.image.url if st.image else None,
        "practical_example": st.practical_example,
        "key_points": st.key_points or [],
        "common_mistakes": st.common_mistakes or [],
        "next_action": st.next_action,
        "requires_task": st.requires_task,
        "task_title": st.task_title,
        "task_prompt": st.task_prompt,
        "task_type": st.task_type,
        "expected_keywords": st.expected_keywords or [],
        "min_answer_chars": st.min_answer_chars,
        "master_guide": st.master_guide or {},
        "status": lock_info.get("status", "pending"),
        "unlocked": lock_info.get("unlocked", False),
        "latest_submission": _serialize_submission(latest) if latest else None,
        "submissions": [_serialize_submission(x) for x in lock_info.get("submissions", [])],
    }


def _build_lesson_steps_payload(user, lesson):
    lock_map = get_step_lock_state(user, lesson)
    steps = list(lesson.steps.order_by("step_order", "id"))
    serialized = [_serialize_step(st, lock_map[st.id]) for st in steps]
    completed_count = sum(1 for x in serialized if x["status"] in ("completed", "approved"))
    corrections_count = sum(1 for x in serialized if x["status"] == "needs_correction")
    approved_count = sum(1 for x in serialized if x["status"] == "approved")
    pending_count = len(serialized) - completed_count - corrections_count
    pct = round((completed_count / len(serialized)) * 100.0, 1) if serialized else 0.0
    return {
        "steps": serialized,
        "summary": {
            "total": len(serialized),
            "completed": completed_count,
            "approved": approved_count,
            "pending": max(0, pending_count),
            "corrections_required": corrections_count,
            "completion_pct": pct,
            "all_cleared": bool(serialized) and completed_count >= len(serialized),
        },
    }


def _sync_course_sidebar(user, course):
    """Returns compact course modules/lessons sidebar summary with real completion counts."""
    lock_state = services.get_lesson_lock_state(user, course)
    modules_out = []
    for lvl in course.levels.prefetch_related("modules__lessons__steps").order_by("level_number"):
        for mod in lvl.modules.order_by("order", "id"):
            lessons_list = []
            for l in mod.lessons.order_by("order_in_module", "global_order"):
                st_ids = list(l.steps.values_list("id", flat=True))
                st_done = models.StepProgress.objects.filter(
                    user=user, step_id__in=st_ids, status__in=("completed", "approved")
                ).count() if st_ids else 0
                st_corr = models.StepProgress.objects.filter(
                    user=user, step_id__in=st_ids, status="needs_correction"
                ).count() if st_ids else 0
                lessons_list.append({
                    "id": l.id,
                    "title": l.title,
                    "status": lock_state.get(l.id, {}).get("status", "available"),
                    "steps_total": len(st_ids),
                    "steps_done": st_done,
                    "steps_correction": st_corr,
                })
            modules_out.append({
                "id": mod.id,
                "level_number": lvl.level_number,
                "level_title": lvl.title,
                "title": mod.title,
                "lessons": lessons_list,
            })
    return modules_out


@require_http_methods(["GET"])
def api_lesson_steps(request, lesson_id):
    err = _require_auth(request)
    if err:
        return err
    lesson = get_object_or_404(models.Lesson.objects.select_related("course"), id=lesson_id)
    lock_state = services.get_lesson_lock_state(request.user, lesson.course)
    if lock_state.get(lesson.id, {}).get("status") == "locked":
        return JsonResponse({"error": "Complete the previous lesson first to unlock this lesson.", "locked": True}, status=403)

    payload = _build_lesson_steps_payload(request.user, lesson)
    video_url = lesson.demo_video_url or lesson.course.tamil_video_url or ""
    embed_url = parse_youtube_embed_url(video_url)
    search_q = lesson.tamil_video_search_query or f"{lesson.title} art tutorial in tamil"

    return JsonResponse({
        "lesson_id": lesson.id,
        "course_slug": lesson.course.slug,
        "course_title": lesson.course.title,
        "introduction_ta": lesson.introduction_ta,
        "video": {
            "url": video_url,
            "embed_url": embed_url,
            "is_embedded": bool(embed_url),
            "title": lesson.tamil_video_title or f"{lesson.title} — Tamil Tutorial",
            "description": lesson.tamil_video_description or "",
            "search_query": search_q,
            "search_url": youtube_search_url(search_q),
        },
        "sidebar_modules": _sync_course_sidebar(request.user, lesson.course),
        **payload,
    })


@require_http_methods(["POST"])
def api_step_complete(request, step_id):
    err = _require_auth(request)
    if err:
        return err
    step = get_object_or_404(models.LessonStep.objects.select_related("lesson__course"), id=step_id)
    if step.requires_task:
        return JsonResponse({"error": "This step requires a practical task submission & approval before unlocking the next step."}, status=400)

    lock_map = get_step_lock_state(request.user, step.lesson)
    if not lock_map.get(step.id, {}).get("unlocked", False):
        return JsonResponse({"error": "Complete the previous step first."}, status=403)

    models.StepProgress.objects.update_or_create(
        user=request.user,
        step=step,
        defaults={"status": "completed", "completed_at": timezone.now()},
    )
    # Mark lesson in progress
    models.LessonProgress.objects.get_or_create(user=request.user, lesson=step.lesson)
    services.log_activity(request.user, "step_completed", f"Completed step '{step.title}' ({step.lesson.title})")
    return JsonResponse({"ok": True, **_build_lesson_steps_payload(request.user, step.lesson)})


@require_http_methods(["POST"])
def api_step_submit(request, step_id):
    err = _require_auth(request)
    if err:
        return err
    step = get_object_or_404(models.LessonStep.objects.select_related("lesson__course"), id=step_id)
    lock_map = get_step_lock_state(request.user, step.lesson)
    if not lock_map.get(step.id, {}).get("unlocked", False):
        return JsonResponse({"error": "Complete the previous step first before submitting this task."}, status=403)

    answer_text = (request.POST.get("answer_text") or "").strip()
    img_file = request.FILES.get("image")
    doc_file = request.FILES.get("document")

    if img_file:
        ierr = _validate_uploaded_image(img_file)
        if ierr:
            return JsonResponse({"error": ierr}, status=400)
    if doc_file:
        derr = _validate_uploaded_document(doc_file)
        if derr:
            return JsonResponse({"error": derr}, status=400)

    img_metrics = {}
    if request.POST.get("image_metrics"):
        try:
            img_metrics = json.loads(request.POST.get("image_metrics"))
        except ValueError:
            img_metrics = {}

    # Preserve every resubmission version (never overwrite!)
    prev_count = models.StepSubmission.objects.filter(user=request.user, step=step).count()
    version = prev_count + 1

    evaluation = evaluate_step_submission(
        step,
        answer_text=answer_text,
        has_image=bool(img_file),
        has_document=bool(doc_file),
        image_metrics=img_metrics,
    )
    new_status = evaluation["verdict"]  # "approved" or "needs_correction"

    sub = models.StepSubmission.objects.create(
        user=request.user,
        step=step,
        version=version,
        answer_text=answer_text,
        image=img_file,
        document=doc_file,
        document_name=doc_file.name[:190] if doc_file else "",
        status=new_status,
        ai_score=evaluation["score"],
        ai_feedback=evaluation,
    )
    models.StepProgress.objects.update_or_create(
        user=request.user,
        step=step,
        defaults={
            "status": new_status,
            "completed_at": timezone.now() if new_status == "approved" else None,
        },
    )
    models.LessonProgress.objects.get_or_create(user=request.user, lesson=step.lesson)
    # Log modest practice time for genuine submissions
    models.PracticeSession.objects.create(
        user=request.user,
        medium=step.lesson.course.medium,
        course=step.lesson.course,
        lesson=step.lesson,
        source="lesson",
        duration_minutes=15 if new_status == "approved" else 10,
        session_date=timezone.localdate(),
        notes=f"Step task v{version}: {step.title}",
    )
    services.log_activity(
        request.user,
        "step_submitted",
        f"Submitted v{version} for '{step.title}' -> {new_status} ({evaluation['score']}/100)",
    )
    new_ach = services.check_and_award_achievements(request.user)
    return JsonResponse({
        "ok": True,
        "submission": _serialize_submission(sub),
        "new_achievements": new_ach,
        **_build_lesson_steps_payload(request.user, step.lesson),
    }, status=201)


# ---------- ADMIN LMS MANAGEMENT (Courses, Modules, Lessons, Steps, Videos, Reviews, Student Progress) ----------

@require_http_methods(["GET"])
def api_admin_lms_tree(request):
    err = _require_admin(request)
    if err:
        return err
    course_id = request.GET.get("course_id")
    courses = list(models.Course.objects.order_by("order", "title").values("id", "slug", "title", "course_type", "skill_level_tier", "tamil_video_url", "tamil_video_title"))
    selected = None
    if course_id:
        c = get_object_or_404(models.Course, id=course_id)
        selected = {
            "id": c.id,
            "slug": c.slug,
            "title": c.title,
            "subtitle": c.subtitle,
            "description": c.description,
            "introduction_ta": c.introduction_ta,
            "skill_level_tier": c.skill_level_tier,
            "tamil_video_url": c.tamil_video_url,
            "tamil_video_title": c.tamil_video_title,
            "tamil_video_description": c.tamil_video_description,
            "outcomes": c.outcomes or [],
            "modules": [],
        }
        for lvl in c.levels.prefetch_related("modules__lessons__steps").order_by("level_number"):
            for mod in lvl.modules.order_by("order", "id"):
                lessons_out = []
                for l in mod.lessons.order_by("order_in_module", "global_order"):
                    lessons_out.append({
                        "id": l.id,
                        "title": l.title,
                        "global_order": l.global_order,
                        "demo_video_url": l.demo_video_url,
                        "tamil_video_title": l.tamil_video_title,
                        "tamil_video_description": l.tamil_video_description,
                        "introduction_ta": l.introduction_ta,
                        "steps": [
                            {
                                "id": st.id,
                                "step_order": st.step_order,
                                "title": st.title,
                                "explanation_ta": st.explanation_ta,
                                "english_terms": st.english_terms or [],
                                "practical_example": st.practical_example,
                                "key_points": st.key_points or [],
                                "common_mistakes": st.common_mistakes or [],
                                "next_action": st.next_action,
                                "requires_task": st.requires_task,
                                "task_title": st.task_title,
                                "task_prompt": st.task_prompt,
                                "task_type": st.task_type,
                                "expected_keywords": st.expected_keywords or [],
                                "min_answer_chars": st.min_answer_chars,
                                "image_url": st.image.url if st.image else None,
                            }
                            for st in l.steps.order_by("step_order", "id")
                        ],
                    })
                selected["modules"].append({
                    "id": mod.id,
                    "level_number": lvl.level_number,
                    "level_title": lvl.title,
                    "title": mod.title,
                    "description": mod.description,
                    "tamil_video_url": mod.tamil_video_url,
                    "tamil_video_title": mod.tamil_video_title,
                    "lessons": lessons_out,
                })

    # Pending & recent step submissions queue
    step_subs = [
        {
            "id": s.id,
            "student_name": s.user.username,
            "student_id": s.user_id,
            "course_title": s.step.lesson.course.title,
            "lesson_title": s.step.lesson.title,
            "step_title": s.step.title,
            "step_order": s.step.step_order,
            "version": s.version,
            "answer_text": s.answer_text,
            "image_url": s.image.url if s.image else None,
            "document_url": s.document.url if s.document else None,
            "document_name": s.document_name,
            "status": s.status,
            "ai_score": s.ai_score,
            "teacher_score": s.teacher_score,
            "teacher_feedback": s.teacher_feedback,
            "submitted_at": s.submitted_at.isoformat(),
        }
        for s in models.StepSubmission.objects.select_related("user", "step__lesson__course").order_by("-submitted_at")[:50]
    ]

    # Per-student LMS progress summary
    total_steps = models.LessonStep.objects.count()
    student_progress = []
    for u in User.objects.order_by("-date_joined")[:40]:
        sp_qs = models.StepProgress.objects.filter(user=u)
        done = sp_qs.filter(status__in=("completed", "approved")).count()
        approved = sp_qs.filter(status="approved").count()
        corr = sp_qs.filter(status="needs_correction").count()
        lessons_done = models.LessonProgress.objects.filter(user=u, status="completed").count()
        student_progress.append({
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "steps_completed": done,
            "steps_approved": approved,
            "steps_corrections": corr,
            "steps_pending": max(0, total_steps - done - corr),
            "lessons_completed": lessons_done,
            "overall_pct": round((done / total_steps) * 100.0, 1) if total_steps else 0.0,
        })

    return JsonResponse({
        "courses": courses,
        "selected_course": selected,
        "step_submissions": step_subs,
        "student_progress": student_progress,
    })


@require_http_methods(["PATCH"])
def api_admin_edit_course(request, course_id):
    err = _require_admin(request)
    if err:
        return err
    c = get_object_or_404(models.Course, id=course_id)
    data = _json_body(request)
    for field in ["title", "subtitle", "description", "introduction_ta", "skill_level_tier", "tamil_video_url", "tamil_video_title", "tamil_video_description", "tamil_video_search_query"]:
        if field in data:
            setattr(c, field, str(data[field] or "").strip())
    if "outcomes" in data and isinstance(data["outcomes"], list):
        c.outcomes = [str(x).strip() for x in data["outcomes"] if str(x).strip()]
    c.save()
    services.log_activity(request.user, "admin_course_edited", f"Updated course '{c.title}'")
    return JsonResponse({"ok": True, "course_id": c.id, "embed_url": parse_youtube_embed_url(c.tamil_video_url)})


@require_http_methods(["PATCH"])
def api_admin_edit_lesson_video(request, lesson_id):
    err = _require_admin(request)
    if err:
        return err
    l = get_object_or_404(models.Lesson, id=lesson_id)
    data = _json_body(request)
    if "title" in data and str(data["title"]).strip():
        l.title = str(data["title"]).strip()
    if "demo_video_url" in data:
        l.demo_video_url = str(data["demo_video_url"] or "").strip()
    if "tamil_video_title" in data:
        l.tamil_video_title = str(data["tamil_video_title"] or "").strip()
    if "tamil_video_description" in data:
        l.tamil_video_description = str(data["tamil_video_description"] or "").strip()
    if "introduction_ta" in data:
        l.introduction_ta = str(data["introduction_ta"] or "").strip()
    l.save()
    services.log_activity(request.user, "admin_lesson_video_updated", f"Updated video/meta for lesson '{l.title}'")
    return JsonResponse({
        "ok": True,
        "lesson_id": l.id,
        "embed_url": parse_youtube_embed_url(l.demo_video_url),
    })


@require_http_methods(["POST"])
def api_admin_create_step(request, lesson_id):
    err = _require_admin(request)
    if err:
        return err
    lesson = get_object_or_404(models.Lesson, id=lesson_id)
    post = request.POST
    title = (post.get("title") or "").strip()
    if not title:
        return JsonResponse({"error": "Step title is required."}, status=400)

    next_order = (lesson.steps.count()) + 1
    img_file = request.FILES.get("image")
    if img_file:
        ierr = _validate_uploaded_image(img_file)
        if ierr:
            return JsonResponse({"error": ierr}, status=400)

    terms = [{"term": t.strip(), "note": ""} for t in (post.get("english_terms") or "").split(",") if t.strip()]
    key_pts = [x.strip() for x in (post.get("key_points") or "").splitlines() if x.strip()]
    mistakes = [x.strip() for x in (post.get("common_mistakes") or "").splitlines() if x.strip()]
    keywords = [x.strip() for x in (post.get("expected_keywords") or "").split(",") if x.strip()]

    st = models.LessonStep.objects.create(
        lesson=lesson,
        step_order=int(post.get("step_order") or next_order),
        title=title,
        explanation_ta=(post.get("explanation_ta") or "").strip(),
        english_terms=terms,
        image=img_file,
        plate_key=lesson.reference_plate_key or "graphite_basics",
        practical_example=(post.get("practical_example") or "").strip(),
        key_points=key_pts,
        common_mistakes=mistakes,
        next_action=(post.get("next_action") or "").strip(),
        requires_task=str(post.get("requires_task", "")).lower() in ("true", "1", "on", "yes"),
        task_title=(post.get("task_title") or "").strip(),
        task_prompt=(post.get("task_prompt") or "").strip(),
        task_type=post.get("task_type") or "mixed",
        expected_keywords=keywords,
        min_answer_chars=int(post.get("min_answer_chars") or 25),
    )
    services.log_activity(request.user, "admin_step_created", f"Added step '{st.title}' to lesson '{lesson.title}'")
    return JsonResponse({"ok": True, "step_id": st.id, "step_order": st.step_order}, status=201)


@require_http_methods(["PATCH", "DELETE"])
def api_admin_edit_step(request, step_id):
    err = _require_admin(request)
    if err:
        return err
    st = get_object_or_404(models.LessonStep, id=step_id)
    if request.method == "DELETE":
        title = st.title
        st.delete()
        services.log_activity(request.user, "admin_step_deleted", f"Deleted step '{title}'")
        return JsonResponse({"ok": True})
    data = _json_body(request)
    for field in ["title", "explanation_ta", "practical_example", "next_action", "task_title", "task_prompt", "task_type"]:
        if field in data:
            setattr(st, field, str(data[field] or "").strip())
    if "requires_task" in data:
        st.requires_task = bool(data["requires_task"])
    if "min_answer_chars" in data:
        st.min_answer_chars = max(10, int(data["min_answer_chars"]))
    if "key_points" in data and isinstance(data["key_points"], list):
        st.key_points = data["key_points"]
    if "common_mistakes" in data and isinstance(data["common_mistakes"], list):
        st.common_mistakes = data["common_mistakes"]
    if "expected_keywords" in data and isinstance(data["expected_keywords"], list):
        st.expected_keywords = data["expected_keywords"]
    st.save()
    return JsonResponse({"ok": True, "step_id": st.id})


@require_http_methods(["POST"])
def api_admin_add_module(request, course_id):
    err = _require_admin(request)
    if err:
        return err
    course = get_object_or_404(models.Course, id=course_id)
    data = _json_body(request)
    title = (data.get("title") or "").strip()
    if not title:
        return JsonResponse({"error": "Module title is required."}, status=400)
    level_num = int(data.get("level_number") or 1)
    lvl = course.levels.filter(level_number=level_num).first() or course.levels.first()
    mod = models.Module.objects.create(
        level=lvl,
        title=title,
        description=(data.get("description") or "").strip(),
        tamil_video_url=(data.get("tamil_video_url") or "").strip(),
        tamil_video_title=(data.get("tamil_video_title") or "").strip(),
        order=lvl.modules.count() + 1,
    )
    services.log_activity(request.user, "admin_module_created", f"Added module '{mod.title}' to {course.title}")
    return JsonResponse({"ok": True, "module_id": mod.id}, status=201)


@require_http_methods(["POST"])
def api_admin_review_step_submission(request, submission_id):
    err = _require_admin(request)
    if err:
        return err
    sub = get_object_or_404(models.StepSubmission.objects.select_related("step__lesson", "user"), id=submission_id)
    data = _json_body(request)
    status = data.get("status")
    if status not in ("approved", "needs_correction"):
        return JsonResponse({"error": "Status must be 'approved' or 'needs_correction'."}, status=400)
    feedback = (data.get("teacher_feedback") or "").strip()
    score = data.get("teacher_score")
    if score is not None and score != "":
        score = max(0.0, min(100.0, float(score)))
    else:
        score = None

    sub.status = status
    sub.teacher_feedback = feedback
    sub.teacher_score = score
    sub.reviewed_by = request.user
    sub.reviewed_at = timezone.now()
    sub.save()

    models.StepProgress.objects.update_or_create(
        user=sub.user,
        step=sub.step,
        defaults={
            "status": status,
            "completed_at": timezone.now() if status == "approved" else None,
        },
    )
    services.log_activity(
        request.user,
        "admin_step_reviewed",
        f"Instructor {status} {sub.user.username}'s submission for '{sub.step.title}'",
    )
    return JsonResponse({"ok": True, "submission": _serialize_submission(sub)})
