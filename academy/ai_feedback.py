"""
AI-Assisted Artwork Feedback Engine for ARTVERSE.
Computes objective visual metrics sent from the browser canvas analyzer (or server-side
file stats fallback), compares against a reference image when supplied, and generates
constructive, medium-aware drawing/painting critique clearly marked as AI-assisted.
"""
import math
import os


AI_DISCLAIMER = (
    "AI-assisted heuristic feedback based on image metrics (value distribution, contrast, "
    "edge density, balance, and reference comparison). It is NOT a verified teacher assessment "
    "and cannot definitively judge personal style or artistic expression."
)


def _clamp(val, lo=0.0, hi=100.0):
    return max(lo, min(hi, float(val)))


def _safe_float(d, key, default=0.0):
    try:
        v = float(d.get(key, default))
        return v if math.isfinite(v) else default
    except (TypeError, ValueError):
        return default


def inspect_file_fallback(file_path: str) -> dict:
    """Minimal pure-Python image stat fallback if client-side metrics weren't supplied."""
    metrics = {"file_bytes": 0, "analysis_source": "server_fallback"}
    if not file_path or not os.path.exists(file_path):
        return metrics
    try:
        size = os.path.getsize(file_path)
        metrics["file_bytes"] = size
        with open(file_path, "rb") as f:
            header = f.read(64)
        # PNG dimensions
        if header.startswith(b"\x89PNG\r\n\x1a\n") and len(header) >= 24:
            metrics["width"] = int.from_bytes(header[16:20], "big")
            metrics["height"] = int.from_bytes(header[20:24], "big")
    except OSError:
        pass
    return metrics


def generate_ai_feedback(artwork, client_metrics: dict = None, reference_metrics: dict = None) -> dict:
    m = dict(client_metrics or artwork.image_metrics or {})
    has_pixel_metrics = "mean_luminance" in m and "contrast_std" in m

    medium_name = artwork.medium.name if artwork.medium else "General Visual Art"
    is_monochrome_medium = any(
        w in medium_name.lower()
        for w in ["graphite", "charcoal", "ink", "pen", "silverpoint", "conte", "scratch", "linocut", "woodcut"]
    )

    if not has_pixel_metrics:
        # Honest fallback when user didn't provide pixel canvas scan
        fallback = inspect_file_fallback(artwork.image.path if artwork.image else "")
        m.update(fallback)
        return {
            "overall_score": None,
            "summary": (
                f"Uploaded artwork '{artwork.title}' ({medium_name}) was stored successfully. "
                "Detailed pixel metrics were unavailable for this file format, so only structural "
                "checklist guidance is provided below. Re-run analysis from the Artwork Portfolio to "
                "scan full value distribution and contrast in your browser."
            ),
            "drawing_accuracy": "Compare primary vertical and horizontal plumb lines carefully against your subject.",
            "proportion_analysis": "Check head-to-body or key landmark ratios using sighting measurement.",
            "shape_analysis": "Verify large abstract shadow shapes before evaluating small contour details.",
            "shading_analysis": "Ensure your shadow family reads distinctly darker than your halftone and light family.",
            "value_distribution": "Aim for a deliberate balance of lights, rich midtones, and grounded dark accents.",
            "composition_feedback": "Check that your focal area sits comfortably away from outer edges with breathing room.",
            "texture_feedback": f"Keep marks consistent with {medium_name} — vary edge sharpness between focal and secondary areas.",
            "strengths": [
                "Artwork successfully archived in your portfolio with full version protection.",
                f"Tagged cleanly under {medium_name} for long-term progress tracking.",
            ],
            "improvements": [
                "Re-upload or open the artwork in the analyzer to compute luminance histogram & reference alignment.",
                "Add personal reflection notes describing what felt most challenging during this piece.",
            ],
            "suggested_exercises": [
                "Complete a 5-value thumbnail study before starting your next detailed piece.",
                "Practice 10-minute blind contour line drills to sharpen eye-hand accuracy.",
            ],
            "reference_comparison": {},
            "metrics_snapshot": m,
            "disclaimer": AI_DISCLAIMER,
        }

    mean_lum = _clamp(_safe_float(m, "mean_luminance", 180), 0, 255)
    contrast_std = _safe_float(m, "contrast_std", 38)
    shadow_pct = _clamp(_safe_float(m, "shadow_pct", 10))
    midtone_pct = _clamp(_safe_float(m, "midtone_pct", 30))
    highlight_pct = _clamp(_safe_float(m, "highlight_pct", 60))
    edge_density = _clamp(_safe_float(m, "edge_density", 12))
    balance_score = _clamp(_safe_float(m, "balance_score", 70))
    dynamic_range = _clamp(_safe_float(m, "dynamic_range", 180), 0, 255)
    avg_saturation = _clamp(_safe_float(m, "avg_saturation", 0))
    w = int(_safe_float(m, "width", artwork.width or 0))
    h = int(_safe_float(m, "height", artwork.height or 0))

    # Derive constructive, honest quantitative observations
    strengths = []
    improvements = []
    exercises = []

    # Value & contrast scoring
    if dynamic_range >= 210:
        value_note = f"Strong tonal span ({int(dynamic_range)}/255): you reach both crisp lights and grounded darks."
        strengths.append("Wide dynamic tonal range supports three-dimensional form clarity.")
    elif dynamic_range >= 145:
        value_note = f"Moderate tonal span ({int(dynamic_range)}/255). Deepening core shadows or occlusion accents will add depth."
        improvements.append("Extend your darkest darks by 1–2 steps on the value scale for greater punch.")
        exercises.append("Draw a 9-step value scale and match your darkest shade to an 8B/charcoal benchmark.")
    else:
        value_note = f"Compressed tonal span ({int(dynamic_range)}/255): values sit close together, which can feel flat or washed out."
        improvements.append("Push contrast between the light family and shadow family so forms turn decisively.")
        exercises.append("Do a 3-value Notan study (pure black, mid-gray, white) from your subject.")

    # Shading distribution
    if shadow_pct < 6:
        shading_note = (
            f"Only {shadow_pct:.1f}% of the frame reads as deep shadow (vs {highlight_pct:.1f}% highlights). "
            "Try consolidating shadow masses and darkening contact edges."
        )
        improvements.append("Increase shadow mass definition—avoid leaving shadow planes as pale midtones.")
    elif shadow_pct > 55:
        shading_note = (
            f"Heavy dark coverage ({shadow_pct:.1f}% deep shadow). Beautiful moody potential; verify that "
            "your lit planes and highlights don't get swallowed."
        )
        strengths.append("Bold commitment to deep shadows creates dramatic chiaroscuro atmosphere.")
    else:
        shading_note = (
            f"Balanced tonal breakdown: {shadow_pct:.1f}% darks, {midtone_pct:.1f}% midtones, "
            f"{highlight_pct:.1f}% lights — well suited for readable sculptural form."
        )
        strengths.append(f"Well-proportioned value distribution ({shadow_pct:.0f}% dark / {midtone_pct:.0f}% mid / {highlight_pct:.0f}% light).")

    # Edge / texture density
    if edge_density > 26:
        texture_note = f"High edge detail ({edge_density:.1f}% edge activity). Watch out for equal sharpness everywhere."
        improvements.append("Soften secondary background edges so the viewer's eye rests naturally on the focal area.")
        exercises.append("Practice lost-and-found edges on a simple sphere or drapery fold.")
    elif edge_density < 6:
        texture_note = f"Very soft/minimal edge density ({edge_density:.1f}%). Great for atmospheric calm or early block-ins."
        improvements.append("Sharpen key focal contours and occlusion lines to anchor structure.")
    else:
        texture_note = f"Healthy edge variety ({edge_density:.1f}% edge density) suggesting readable planes and controlled mark-making."
        strengths.append("Controlled edge density keeps forms legible without visual clutter.")

    # Composition & balance
    aspect = (w / h) if (w and h) else 1.0
    if balance_score >= 72:
        comp_note = f"Visual weight is comfortably balanced (score {balance_score:.0f}/100, aspect {aspect:.2f}:1)."
        strengths.append("Thoughtful visual balance anchors the focal point inside the picture plane.")
    else:
        comp_note = f"Visual weight tilts noticeably toward one side (balance {balance_score:.0f}/100, aspect {aspect:.2f}:1)."
        improvements.append("Re-check margins and crop/counterbalance negative spaces on the lighter side.")
        exercises.append("Sketch 4 postage-stamp thumbnail compositions before beginning your next piece.")

    # Shape & proportion heuristic
    if is_monochrome_medium and avg_saturation > 28:
        shape_note = (
            f"Warm/cool paper tint or lighting cast detected (avg saturation {avg_saturation:.0f}%). "
            "When photographing drawings, shoot near diffused daylight to evaluate true graphite/charcoal values."
        )
    else:
        shape_note = (
            f"Primary silhouettes read against a mean brightness of {mean_lum:.0f}/255. "
            "Double-check angles with horizontal and vertical plumb lines at arm's length."
        )

    prop_note = (
        "Use comparative sighting: measure the height-to-width ratio of your largest mass first, "
        "and compare negative shapes around the perimeter."
    )
    accuracy_note = (
        "Flip your artwork horizontally (mirror check) for 10 seconds—symmetrical tilt errors and "
        "skewed verticals become immediately obvious."
    )

    # Reference comparison (when user uploaded reference image!)
    ref_cmp = {}
    if reference_metrics and "mean_luminance" in reference_metrics:
        ref_lum = _safe_float(reference_metrics, "mean_luminance", mean_lum)
        ref_std = _safe_float(reference_metrics, "contrast_std", contrast_std)
        ref_edge = _safe_float(reference_metrics, "edge_density", edge_density)
        lum_diff = abs(mean_lum - ref_lum)
        std_diff = abs(contrast_std - ref_std)
        edge_diff = abs(edge_density - ref_edge)
        tonal_match = _clamp(100 - (lum_diff * 0.45 + std_diff * 0.9))
        structure_hint = _clamp(_safe_float(reference_metrics, "structural_similarity", 0))
        if structure_hint == 0:
            structure_hint = _clamp(100 - edge_diff * 2.1 - lum_diff * 0.25)

        ref_cmp = {
            "has_reference": True,
            "tonal_match_pct": round(tonal_match, 1),
            "edge_alignment_pct": round(structure_hint, 1),
            "brightness_delta": round(mean_lum - ref_lum, 1),
            "contrast_delta": round(contrast_std - ref_std, 1),
            "note": (
                f"Compared to reference: tonal value match is ~{tonal_match:.0f}% "
                f"({'brighter' if mean_lum > ref_lum + 8 else 'darker' if mean_lum < ref_lum - 8 else 'very close brightness'}), "
                f"and contrast delta is {contrast_std - ref_std:+.1f} std dev."
            ),
        }
        if mean_lum - ref_lum > 18:
            improvements.append("Compared with your reference, your artwork is noticeably lighter overall—deepen core shadows.")
        elif ref_lum - mean_lum > 18:
            improvements.append("Compared with your reference, your values run darker—lift or protect bright highlight planes.")
        else:
            strengths.append("Overall value key aligns closely with your uploaded reference image.")
    else:
        ref_cmp = {"has_reference": False}

    # Always include a helpful medium-specific exercise
    exercises.append(f"Spend 15 minutes doing a focused value-study thumbnail in {medium_name} targeting your weakest edge transition.")
    if not improvements:
        improvements.append("Try pushing atmospheric depth by softening distant contours by one grade.")
    if not strengths:
        strengths.append("Clear effort in developing structured tonal studies.")

    # Compute transparent composite heuristic score (not presented as definitive grade)
    range_score = _clamp((dynamic_range / 230.0) * 100.0)
    contrast_score = _clamp(100.0 - abs(contrast_std - 62.0) * 1.1)
    edge_score = _clamp(100.0 - abs(edge_density - 14.0) * 2.2)
    overall = round(range_score * 0.30 + contrast_score * 0.25 + balance_score * 0.25 + edge_score * 0.20, 1)

    return {
        "overall_score": overall,
        "summary": (
            f"Heuristic scan of '{artwork.title}' ({medium_name}) complete. "
            f"Dynamic range: {int(dynamic_range)}/255 · Contrast σ: {contrast_std:.1f} · "
            f"Balance: {balance_score:.0f}/100 · Edge density: {edge_density:.1f}%."
        ),
        "drawing_accuracy": accuracy_note,
        "proportion_analysis": prop_note,
        "shape_analysis": shape_note,
        "shading_analysis": shading_note,
        "value_distribution": value_note,
        "composition_feedback": comp_note,
        "texture_feedback": texture_note,
        "strengths": strengths,
        "improvements": improvements,
        "suggested_exercises": exercises,
        "reference_comparison": ref_cmp,
        "metrics_snapshot": m,
        "disclaimer": AI_DISCLAIMER,
    }
