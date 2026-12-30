from django.contrib import admin
from . import models

for model in [
    models.ArtCategory,
    models.ArtMedium,
    models.StudentProfile,
    models.Course,
    models.CourseEnrollment,
    models.CourseLevel,
    models.Module,
    models.Lesson,
    models.LessonProgress,
    models.Artwork,
    models.AssignmentSubmission,
    models.ArtworkFeedback,
    models.PracticeSession,
    models.SkillAssessment,
    models.ArtworkComparison,
    models.ArtJournalEntry,
    models.DailyChallenge,
    models.ChallengeSubmission,
    models.Achievement,
    models.UserAchievement,
    models.MaterialGuide,
    models.ArtHistoryEntry,
    models.MonthlyReportRecord,
    models.ActivityLog,
    models.LessonStep,
    models.StepProgress,
    models.StepSubmission,
]:
    admin.site.register(model)
