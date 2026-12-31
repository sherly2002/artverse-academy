from django.conf import settings
from django.db import models
from django.utils import timezone


SKILL_CHOICES = [
    ("line_control", "Line Control"),
    ("proportion", "Proportion"),
    ("shape_accuracy", "Shape Accuracy"),
    ("perspective", "Perspective"),
    ("shading", "Shading"),
    ("blending", "Blending"),
    ("value_control", "Value Control"),
    ("texture", "Texture"),
    ("composition", "Composition"),
    ("colour_theory", "Colour Theory"),
    ("observation", "Observation"),
    ("realism", "Realism"),
    ("creativity", "Creativity"),
]

SKILL_KEYS = [k for k, _ in SKILL_CHOICES]
SKILL_LABELS = dict(SKILL_CHOICES)

DIFFICULTY_CHOICES = [
    ("Level 1", "Level 1 – Absolute Beginner"),
    ("Level 2", "Level 2 – Basic Skills"),
    ("Level 3", "Level 3 – Foundation"),
    ("Level 4", "Level 4 – Intermediate"),
    ("Level 5", "Level 5 – Advanced"),
    ("Level 6", "Level 6 – Expert"),
    ("Level 7", "Level 7 – Professional Mastery"),
]


class ArtCategory(models.Model):
    slug = models.SlugField(max_length=80, unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    section = models.CharField(
        max_length=32,
        default="mediums",
        choices=[
            ("mediums", "Art Mediums"),
            ("fundamentals", "Fundamentals"),
            ("specialized", "Specialized Courses"),
            ("portrait", "Portrait Master Academy"),
        ],
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class ArtMedium(models.Model):
    slug = models.SlugField(max_length=100, unique=True)
    name = models.CharField(max_length=140)
    category = models.ForeignKey(ArtCategory, on_delete=models.CASCADE, related_name="mediums")
    summary = models.TextField(blank=True)
    history_note = models.TextField(blank=True)
    starter_tools = models.JSONField(default=list, blank=True)
    plate_key = models.CharField(max_length=80, default="graphite_basics")
    is_custom = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["category__order", "order", "name"]

    def __str__(self):
        return f"{self.name} ({self.category.name})"


class StudentProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    display_name = models.CharField(max_length=120, blank=True)
    role = models.CharField(
        max_length=20,
        default="student",
        choices=[("student", "Student"), ("admin", "Admin / Instructor")],
    )
    bio = models.TextField(blank=True)
    avatar = models.FileField(upload_to="avatars/", blank=True, null=True)
    theme = models.CharField(max_length=10, default="light", choices=[("light", "Light"), ("dark", "Dark")])
    experience_level = models.CharField(max_length=60, default="Level 1 – Absolute Beginner")
    daily_goal_minutes = models.PositiveIntegerField(default=30)
    weekly_goal_hours = models.FloatField(default=5.0)
    weekly_goal_artworks = models.PositiveIntegerField(default=3)
    selected_mediums = models.ManyToManyField(ArtMedium, blank=True, related_name="interested_students")
    focus_skills = models.JSONField(default=list, blank=True)
    email_reminders = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.display_name or self.user.username} ({self.role})"


class Course(models.Model):
    COURSE_TYPES = [
        ("foundation", "Art Fundamentals"),
        ("medium", "Medium Course"),
        ("specialized", "Specialized Course"),
        ("portrait", "Portrait Master Academy"),
    ]
    slug = models.SlugField(max_length=120, unique=True)
    title = models.CharField(max_length=180)
    subtitle = models.CharField(max_length=240, blank=True)
    course_type = models.CharField(max_length=24, choices=COURSE_TYPES, default="medium")
    category = models.ForeignKey(ArtCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="courses")
    medium = models.ForeignKey(ArtMedium, on_delete=models.SET_NULL, null=True, blank=True, related_name="courses")
    description = models.TextField()
    introduction_ta = models.TextField(blank=True)
    skill_level_tier = models.CharField(
        max_length=50,
        default="Beginner to Advanced",
        choices=[
            ("Beginner", "Beginner"),
            ("Intermediate", "Intermediate"),
            ("Advanced", "Advanced"),
            ("Beginner to Advanced", "Beginner → Intermediate → Advanced"),
        ],
    )
    tamil_video_url = models.URLField(blank=True)
    tamil_video_title = models.CharField(max_length=220, blank=True)
    tamil_video_description = models.TextField(blank=True)
    tamil_video_search_query = models.CharField(max_length=220, blank=True)
    outcomes = models.JSONField(default=list, blank=True)
    plate_key = models.CharField(max_length=80, default="graphite_basics")
    estimated_hours = models.PositiveIntegerField(default=40)
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title


class CourseEnrollment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField(auto_now_add=True)
    last_accessed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ("user", "course")
        ordering = ["-last_accessed_at"]


class CourseLevel(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="levels")
    level_number = models.PositiveSmallIntegerField()  # 1..7
    title = models.CharField(max_length=160)
    summary = models.TextField()
    focus_outcome = models.TextField(blank=True)
    final_project_title = models.CharField(max_length=200, blank=True)
    final_project_brief = models.TextField(blank=True)

    class Meta:
        unique_together = ("course", "level_number")
        ordering = ["level_number"]

    def __str__(self):
        return f"{self.course.title} - L{self.level_number}: {self.title}"


class Module(models.Model):
    level = models.ForeignKey(CourseLevel, on_delete=models.CASCADE, related_name="modules")
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=1)
    tamil_video_url = models.URLField(blank=True)
    tamil_video_title = models.CharField(max_length=220, blank=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.level} / {self.title}"


class Lesson(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="lessons")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    order_in_module = models.PositiveIntegerField(default=1)
    global_order = models.PositiveIntegerField(default=1)
    slug = models.SlugField(max_length=140)
    title = models.CharField(max_length=200)
    difficulty_level = models.CharField(max_length=80, default="Level 1 – Absolute Beginner")
    estimated_minutes = models.PositiveIntegerField(default=35)
    learning_objectives = models.JSONField(default=list, blank=True)
    materials_required = models.JSONField(default=list, blank=True)
    reference_plate_key = models.CharField(max_length=80, default="graphite_basics")
    reference_image = models.FileField(upload_to="lessons/references/", blank=True, null=True)
    demo_plate_key = models.CharField(max_length=80, default="shading_sphere")
    demo_image = models.FileField(upload_to="lessons/demos/", blank=True, null=True)
    demo_video_url = models.URLField(blank=True)
    tamil_video_title = models.CharField(max_length=220, blank=True)
    tamil_video_description = models.TextField(blank=True)
    tamil_video_search_query = models.CharField(max_length=220, blank=True)
    introduction_ta = models.TextField(blank=True)
    step_by_step = models.JSONField(default=list, blank=True)
    technique_explanation = models.TextField(blank=True)
    common_mistakes = models.JSONField(default=list, blank=True)
    how_to_correct = models.JSONField(default=list, blank=True)
    professional_tips = models.JSONField(default=list, blank=True)
    practice_exercises = models.JSONField(default=list, blank=True)
    homework_assignment = models.JSONField(default=dict, blank=True)
    assessment_questions = models.JSONField(default=list, blank=True)
    primary_skills = models.JSONField(default=list, blank=True)
    is_project = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["global_order", "id"]
        unique_together = ("course", "slug")

    def __str__(self):
        return f"{self.course.title} [{self.global_order}] {self.title}"


class LessonProgress(models.Model):
    STATUS_CHOICES = [
        ("in_progress", "In Progress"),
        ("completed", "Completed"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lesson_progress")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="student_progress")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="in_progress")
    completed_exercises = models.JSONField(default=list, blank=True)
    quiz_score = models.FloatField(null=True, blank=True)
    quiz_passed = models.BooleanField(default=False)
    homework_submitted = models.BooleanField(default=False)
    time_spent_minutes = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("user", "lesson")
        ordering = ["-started_at"]


class Artwork(models.Model):
    SOURCE_CHOICES = [
        ("upload", "Physical Artwork Upload"),
        ("studio", "Practice Studio"),
        ("challenge", "Daily Challenge"),
        ("assignment", "Course Assignment"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="artworks")
    title = models.CharField(max_length=180)
    medium = models.ForeignKey(ArtMedium, on_delete=models.SET_NULL, null=True, blank=True, related_name="artworks")
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True, related_name="artworks")
    lesson = models.ForeignKey(Lesson, on_delete=models.SET_NULL, null=True, blank=True, related_name="artworks")
    parent_artwork = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="revisions",
    )
    version_number = models.PositiveIntegerField(default=1)
    image = models.FileField(upload_to="artworks/")
    reference_image = models.FileField(upload_to="references/", blank=True, null=True)
    creation_date = models.DateField(default=timezone.localdate)
    difficulty_level = models.CharField(max_length=80, default="Level 1 – Absolute Beginner")
    category_tag = models.CharField(max_length=80, default="Study")
    description = models.TextField(blank=True)
    personal_notes = models.TextField(blank=True)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="upload")
    is_portrait = models.BooleanField(default=False)
    is_professional_project = models.BooleanField(default=False)
    width = models.PositiveIntegerField(default=0)
    height = models.PositiveIntegerField(default=0)
    image_metrics = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creation_date", "-created_at"]

    def __str__(self):
        return f"{self.title} v{self.version_number} ({self.user.username})"


class AssignmentSubmission(models.Model):
    STATUS_CHOICES = [
        ("submitted", "Submitted"),
        ("reviewed", "Reviewed by Instructor"),
        ("needs_revision", "Needs Revision"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="submissions")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="submissions")
    artwork = models.ForeignKey(Artwork, on_delete=models.SET_NULL, null=True, blank=True, related_name="assignments")
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="submitted")
    teacher_feedback = models.TextField(blank=True)
    teacher_grade = models.PositiveSmallIntegerField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_submissions",
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-submitted_at"]


class ArtworkFeedback(models.Model):
    TYPE_CHOICES = [
        ("ai", "AI-Assisted Feedback"),
        ("teacher", "Verified Teacher Assessment"),
    ]
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE, related_name="feedbacks")
    feedback_type = models.CharField(max_length=16, choices=TYPE_CHOICES, default="ai")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="authored_feedbacks",
    )
    overall_score = models.FloatField(null=True, blank=True)
    summary = models.TextField(blank=True)
    drawing_accuracy = models.TextField(blank=True)
    proportion_analysis = models.TextField(blank=True)
    shape_analysis = models.TextField(blank=True)
    shading_analysis = models.TextField(blank=True)
    value_distribution = models.TextField(blank=True)
    composition_feedback = models.TextField(blank=True)
    texture_feedback = models.TextField(blank=True)
    strengths = models.JSONField(default=list, blank=True)
    improvements = models.JSONField(default=list, blank=True)
    suggested_exercises = models.JSONField(default=list, blank=True)
    reference_comparison = models.JSONField(default=dict, blank=True)
    metrics_snapshot = models.JSONField(default=dict, blank=True)
    disclaimer = models.CharField(
        max_length=260,
        default="AI-assisted quantitative and visual heuristic analysis. It is not a substitute for a verified instructor critique and cannot definitively judge artistic expression.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class PracticeSession(models.Model):
    SOURCE_CHOICES = [
        ("studio", "Practice Studio"),
        ("lesson", "Lesson Study"),
        ("challenge", "Daily Challenge"),
        ("manual", "Manual Studio Log"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="practice_sessions")
    medium = models.ForeignKey(ArtMedium, on_delete=models.SET_NULL, null=True, blank=True, related_name="practice_sessions")
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True, related_name="practice_sessions")
    lesson = models.ForeignKey(Lesson, on_delete=models.SET_NULL, null=True, blank=True, related_name="practice_sessions")
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="manual")
    duration_minutes = models.PositiveIntegerField(default=15)
    session_date = models.DateField(default=timezone.localdate)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-session_date", "-created_at"]


class SkillAssessment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="skill_assessments")
    skill_key = models.CharField(max_length=40, choices=SKILL_CHOICES)
    score = models.FloatField()  # 0..100
    source = models.CharField(max_length=40, default="self_assessment")  # self_assessment | lesson_quiz | teacher_review
    notes = models.TextField(blank=True)
    assessed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-assessed_at"]


class ArtworkComparison(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comparisons")
    title = models.CharField(max_length=180)
    comparison_type = models.CharField(max_length=60, default="Progress")  # First vs Latest, Portrait, Shading, Proportions
    artwork_before = models.ForeignKey(Artwork, on_delete=models.CASCADE, related_name="comparisons_as_before")
    artwork_after = models.ForeignKey(Artwork, on_delete=models.CASCADE, related_name="comparisons_as_after")
    improvement_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class ArtJournalEntry(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="journal_entries")
    entry_date = models.DateField(default=timezone.localdate)
    title = models.CharField(max_length=180, blank=True)
    learned_today = models.TextField(blank=True)
    practiced = models.TextField(blank=True)
    difficulties = models.TextField(blank=True)
    mistakes_made = models.TextField(blank=True)
    improved = models.TextField(blank=True)
    next_practice = models.TextField(blank=True)
    mood = models.CharField(max_length=40, default="Focused")
    hours_practiced = models.FloatField(default=0.0)
    medium = models.ForeignKey(ArtMedium, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-entry_date", "-created_at"]


class DailyChallenge(models.Model):
    CHALLENGE_TYPES = [("daily", "Daily Challenge"), ("weekly", "Weekly Challenge")]
    slug = models.SlugField(max_length=120, unique=True)
    title = models.CharField(max_length=180)
    challenge_type = models.CharField(max_length=16, choices=CHALLENGE_TYPES, default="daily")
    medium = models.ForeignKey(ArtMedium, on_delete=models.SET_NULL, null=True, blank=True)
    difficulty = models.CharField(max_length=60, default="Level 1 – Absolute Beginner")
    target_skill = models.CharField(max_length=40, choices=SKILL_CHOICES, default="line_control")
    estimated_minutes = models.PositiveIntegerField(default=25)
    description = models.TextField()
    instructions = models.JSONField(default=list, blank=True)
    tips = models.JSONField(default=list, blank=True)
    plate_key = models.CharField(max_length=80, default="line_control")
    rotation_order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["challenge_type", "rotation_order"]


class ChallengeSubmission(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="challenge_submissions")
    challenge = models.ForeignKey(DailyChallenge, on_delete=models.CASCADE, related_name="submissions")
    artwork = models.ForeignKey(Artwork, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True)
    submitted_date = models.DateField(default=timezone.localdate)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]


class Achievement(models.Model):
    key = models.SlugField(max_length=80, unique=True)
    title = models.CharField(max_length=120)
    description = models.TextField()
    category = models.CharField(max_length=60, default="Milestone")
    icon = models.CharField(max_length=32, default="award")
    criteria_label = models.CharField(max_length=120, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "title"]


class UserAchievement(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="achievements")
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE, related_name="earners")
    unlocked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "achievement")
        ordering = ["-unlocked_at"]


class MaterialGuide(models.Model):
    slug = models.SlugField(max_length=120, unique=True)
    category = models.CharField(max_length=80)
    name = models.CharField(max_length=160)
    description = models.TextField()
    how_to_use = models.TextField()
    beginner_recommendation = models.TextField()
    maintenance = models.TextField()
    common_mistakes = models.JSONField(default=list, blank=True)
    specs = models.JSONField(default=list, blank=True)
    plate_key = models.CharField(max_length=80, default="tools_graphite")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["category", "order", "name"]


class ArtHistoryEntry(models.Model):
    ENTRY_TYPES = [
        ("movement", "Art Movement"),
        ("artist", "Famous Artist"),
        ("tradition", "Traditional Art Culture"),
    ]
    slug = models.SlugField(max_length=120, unique=True)
    entry_type = models.CharField(max_length=20, choices=ENTRY_TYPES, default="movement")
    title = models.CharField(max_length=180)
    period = models.CharField(max_length=100, blank=True)
    region = models.CharField(max_length=120, blank=True)
    summary = models.TextField()
    educational_notes = models.TextField(blank=True)
    key_characteristics = models.JSONField(default=list, blank=True)
    notable_works = models.JSONField(default=list, blank=True)
    plate_key = models.CharField(max_length=80, default="composition_thirds")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["entry_type", "order", "title"]


class MonthlyReportRecord(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="monthly_reports")
    year = models.PositiveIntegerField()
    month = models.PositiveSmallIntegerField()
    goals_text = models.TextField(blank=True)
    summary_snapshot = models.JSONField(default=dict, blank=True)
    generated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "year", "month")
        ordering = ["-year", "-month"]


class ActivityLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=120)
    detail = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


# ---------- INTERACTIVE STEP-BY-STEP LMS MODELS ----------

class LessonStep(models.Model):
    TASK_TYPES = [
        ("mixed", "Text Answer + Optional Image/Document"),
        ("text", "Written Answer"),
        ("image", "Image / Screenshot Upload"),
        ("document", "Document Upload"),
    ]
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="steps")
    step_order = models.PositiveIntegerField(default=1)
    title = models.CharField(max_length=200)
    explanation_ta = models.TextField(blank=True)
    english_terms = models.JSONField(default=list, blank=True)
    plate_key = models.CharField(max_length=80, default="graphite_basics")
    image = models.FileField(upload_to="steps/images/", blank=True, null=True)
    practical_example = models.TextField(blank=True)
    key_points = models.JSONField(default=list, blank=True)
    common_mistakes = models.JSONField(default=list, blank=True)
    next_action = models.TextField(blank=True)
    requires_task = models.BooleanField(default=False)
    task_title = models.CharField(max_length=200, blank=True)
    task_prompt = models.TextField(blank=True)
    task_type = models.CharField(max_length=20, choices=TASK_TYPES, default="mixed")
    expected_keywords = models.JSONField(default=list, blank=True)
    min_answer_chars = models.PositiveIntegerField(default=25)
    master_guide = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["step_order", "id"]
        unique_together = ("lesson", "step_order")

    def __str__(self):
        return f"{self.lesson.title} · Step {self.step_order}: {self.title}"


class StepProgress(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("submitted", "Submitted"),
        ("needs_correction", "Corrections Required"),
        ("approved", "Approved"),
        ("completed", "Completed"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="step_progress")
    step = models.ForeignKey(LessonStep, on_delete=models.CASCADE, related_name="student_progress")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="pending")
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "step")
        ordering = ["step__step_order"]


class StepSubmission(models.Model):
    STATUS_CHOICES = [
        ("submitted", "Submitted"),
        ("needs_correction", "Corrections Required"),
        ("approved", "Approved"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="step_submissions")
    step = models.ForeignKey(LessonStep, on_delete=models.CASCADE, related_name="submissions")
    version = models.PositiveIntegerField(default=1)
    answer_text = models.TextField(blank=True)
    image = models.FileField(upload_to="step_submissions/images/", blank=True, null=True)
    document = models.FileField(upload_to="step_submissions/docs/", blank=True, null=True)
    document_name = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="submitted")
    ai_score = models.FloatField(null=True, blank=True)
    ai_feedback = models.JSONField(default=dict, blank=True)
    teacher_score = models.FloatField(null=True, blank=True)
    teacher_feedback = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_step_submissions",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version", "-submitted_at"]

