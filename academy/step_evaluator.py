"""
Interactive Step-by-Step LMS helpers:
- Safe YouTube URL -> embed URL parser (supports watch?v=, youtu.be/, shorts/, embed/)
- Strict AI-assisted evaluation engine for step submissions (text + image + document)
- Sequential step lock/unlock state calculator
"""
import re
from urllib.parse import parse_qs, quote_plus, urlparse


_YT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def parse_youtube_embed_url(raw_url: str) -> str:
    """Returns a clean privacy-enhanced YouTube embed URL or '' if invalid/empty."""
    if not raw_url:
        return ""
    u = str(raw_url).strip()
    try:
        parsed = urlparse(u)
    except ValueError:
        return ""
    host = (parsed.netloc or "").lower().replace("www.", "").replace("m.", "")
    vid = ""
    if host == "youtu.be":
        vid = parsed.path.lstrip("/").split("/")[0]
    elif host in ("youtube.com", "youtube-nocookie.com"):
        if parsed.path.startswith("/embed/"):
            vid = parsed.path.split("/embed/")[1].split("/")[0]
        elif parsed.path.startswith("/shorts/"):
            vid = parsed.path.split("/shorts/")[1].split("/")[0]
        elif parsed.path == "/watch":
            vid = (parse_qs(parsed.query).get("v") or [""])[0]
    if _YT_ID_RE.match(vid):
        return f"https://www.youtube-nocookie.com/embed/{vid}?rel=0"
    return ""


def youtube_search_url(query: str) -> str:
    q = (query or "art drawing tutorial in tamil").strip()
    return f"https://www.youtube.com/results?search_query={quote_plus(q)}"


def evaluate_step_submission(step, answer_text: str, has_image: bool, has_document: bool, image_metrics: dict = None) -> dict:
    """
    Honest, rubric-based AI-assisted evaluation of a student's step submission.
    Strictly DOES NOT auto-approve empty, gibberish, missing-file, or weak answers.
    """
    text = (answer_text or "").strip()
    text_lower = text.lower()
    words = [w for w in re.split(r"\s+", text) if w]
    unique_words = {re.sub(r"[^a-z0-9\u0b80-\u0bff]", "", w.lower()) for w in words}
    unique_words.discard("")

    mistakes = []
    why_incorrect = []
    suggestions = []
    matched_terms = []
    missing_terms = []
    critical_fail = False
    score = 0.0

    # 1. File requirement check
    if step.task_type == "image" and not has_image:
        critical_fail = True
        mistakes.append("Required image / screenshot upload is missing.")
        why_incorrect.append("This practical step needs visual proof of your practice so technique, proportions, and shading can be evaluated.")
        suggestions.append("Take a clear daylight photo or save a PNG screenshot from the Practice Studio and upload it before resubmitting.")
    elif step.task_type == "document" and not has_document:
        critical_fail = True
        mistakes.append("Required document file upload is missing.")
        why_incorrect.append("Your worksheet, notes, or structured assignment file must be attached for review.")
        suggestions.append("Attach your PDF, DOCX, or TXT document and click Resubmit.")

    # 2. Written answer quality & effort check (max 45 pts)
    min_chars = max(15, int(step.min_answer_chars or 25))
    if step.task_type in ("text", "mixed") or text:
        if len(text) == 0 and not has_image and not has_document:
            critical_fail = True
            mistakes.append("Submission is empty.")
            why_incorrect.append("No written explanation, screenshot, or document was provided.")
        elif len(text) < min_chars:
            if step.task_type == "text" or (not has_image and not has_document):
                critical_fail = True
            mistakes.append(f"Written explanation is too short ({len(text)} chars; recommended at least {min_chars} chars).")
            why_incorrect.append("A very brief reply does not show that you understood the step's method, key observations, or mistakes to avoid.")
            suggestions.append("Explain what you practiced in 2–4 clear sentences (in Tamil or English), mentioning the technique used and what you noticed.")
            score += max(5.0, (len(text) / min_chars) * 20.0)
        elif len(unique_words) <= 3 and len(words) >= 6:
            critical_fail = True
            mistakes.append("Answer appears repetitive rather than a genuine reflection.")
            why_incorrect.append("Repeating the same word or placeholder does not demonstrate understanding of the lesson.")
            suggestions.append("Write an honest reflection describing your actual process and observations.")
            score += 6.0
        else:
            # Score length & vocabulary richness smoothly
            len_ratio = min(1.0, len(text) / max(min_chars * 2.2, 80))
            rich_ratio = min(1.0, len(unique_words) / 14.0)
            score += 22.0 + len_ratio * 13.0 + rich_ratio * 10.0
    elif has_image or has_document:
        # Image/doc only step with optional text
        score += 32.0

    # 3. Concept / technical keyword coverage check (max 30 pts)
    expected = [str(k).strip() for k in (step.expected_keywords or []) if str(k).strip()]
    if expected:
        for kw in expected:
            if kw.lower() in text_lower:
                matched_terms.append(kw)
            else:
                missing_terms.append(kw)
        ratio = len(matched_terms) / len(expected)
        score += ratio * 30.0
        if ratio < 0.34 and text:
            mistakes.append(f"Key lesson concepts missing from your answer: {', '.join(missing_terms[:4])}.")
            why_incorrect.append("Mentioning core technical terms confirms you connected your practice directly to this step's concept.")
            suggestions.append(f"Update your answer to briefly describe how you applied: {', '.join(missing_terms[:3])}.")
    else:
        score += 24.0

    # 4. Visual / document evidence check (max 25 pts)
    image_notes = ""
    if has_image:
        m = image_metrics or {}
        if "dynamic_range" in m and "contrast_std" in m:
            dr = float(m.get("dynamic_range") or 0)
            bal = float(m.get("balance_score") or 70)
            if dr < 60:
                score += 10.0
                mistakes.append(f"Uploaded artwork/screenshot looks nearly blank or very low contrast (range {int(dr)}/255).")
                why_incorrect.append("Very faint marks or poor lighting make value control hard to verify.")
                suggestions.append("Photograph your work in even daylight, darken shadow strokes, and ensure the drawing fills the frame clearly.")
                image_notes = f"Image scan: Dynamic range {int(dr)}/255 (low), balance {bal:.0f}/100."
            elif dr < 130:
                score += 17.0
                suggestions.append(f"Contrast is moderate (range {int(dr)}/255). Deepening core shadows will strengthen form clarity.")
                image_notes = f"Image scan: Dynamic range {int(dr)}/255 (moderate), balance {bal:.0f}/100."
            else:
                score += 25.0
                image_notes = f"Image scan: Strong dynamic range ({int(dr)}/255), balance {bal:.0f}/100."
        else:
            score += 20.0
            image_notes = "Image uploaded successfully (basic check passed)."
    elif has_document:
        score += 20.0
        image_notes = "Document attachment received successfully."
    elif step.task_type == "mixed":
        # Mixed step prefers evidence too, partial credit only
        score += 12.0
        suggestions.append("Adding a photo/screenshot of your practice alongside your written answer gives a stronger evaluation.")

    final_score = round(max(0.0, min(100.0, score)), 1)
    approved = (not critical_fail) and (final_score >= 70.0)

    if approved:
        verdict = "approved"
        summary = f"Good work! Your submission meets this step's requirements (AI score: {final_score:.0f}/100). Next step is now unlocked."
        correct_method = (
            f"You demonstrated the core workflow for '{step.title}'. Continue applying these checkpoints: "
            + "; ".join((step.key_points or ["Keep construction light", "Check proportions early"])[:3])
        )
    else:
        verdict = "needs_correction"
        summary = (
            f"Corrections required before unlocking the next step (AI score: {final_score:.0f}/100; 70 required). "
            "Review the mistakes below, revise your work, and resubmit — or request instructor manual review."
        )
        correct_method = (
            step.practical_example
            or f"Re-read the explanation for '{step.title}', follow the key points carefully, and include concrete observations from your actual practice."
        )

    return {
        "verdict": verdict,
        "score": final_score,
        "summary": summary,
        "mistakes": mistakes,
        "why_incorrect": why_incorrect,
        "correct_method": correct_method,
        "suggestions": suggestions or ["Keep documenting your dates and saving progress versions in your Portfolio."],
        "matched_terms": matched_terms,
        "missing_terms": missing_terms,
        "image_notes": image_notes,
        "disclaimer": (
            "AI-assisted rubric evaluation based on your written concepts, technical term coverage, "
            "and uploaded image/document metrics. It cannot replace a human art instructor — use "
            "Instructor Manual Review anytime for personalized critique."
        ),
    }


def get_step_lock_state(user, lesson) -> dict:
    """
    Returns dict step_id -> {status, unlocked, progress, latest_submission, submissions}
    Sequential rule: Step 1 is always unlocked. Step N unlocks only after Step N-1 is 'completed' or 'approved'.
    """
    from . import models

    steps = list(lesson.steps.order_by("step_order", "id"))
    prog_map = {
        p.step_id: p
        for p in models.StepProgress.objects.filter(user=user, step__lesson=lesson)
    }
    subs_map = {}
    for s in models.StepSubmission.objects.filter(user=user, step__lesson=lesson).order_by("-version", "-submitted_at"):
        subs_map.setdefault(s.step_id, []).append(s)

    state = {}
    prev_cleared = True
    for st in steps:
        p = prog_map.get(st.id)
        subs = subs_map.get(st.id, [])
        status = p.status if p else "pending"
        unlocked = prev_cleared or (status in ("completed", "approved"))
        state[st.id] = {
            "status": status,
            "unlocked": unlocked,
            "progress": p,
            "latest_submission": subs[0] if subs else None,
            "submissions": subs,
        }
        prev_cleared = status in ("completed", "approved")
    return state
