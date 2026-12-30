from django.urls import path
from . import views, views_extra, views_lms

urlpatterns = [
    # Public & Auth
    path("public/stats/", views.api_public_stats),
    path("auth/me/", views.api_auth_me),
    path("auth/register/", views.api_auth_register),
    path("auth/login/", views.api_auth_login),
    path("auth/logout/", views.api_auth_logout),

    # Dashboard
    path("dashboard/", views.api_dashboard),

    # Catalog & Courses
    path("categories/", views.api_catalog_categories),
    path("mediums/", views.api_mediums),
    path("mediums/<int:medium_id>/toggle/", views.api_medium_toggle_interest),
    path("courses/", views.api_courses),
    path("courses/<slug:slug>/", views.api_course_detail),
    path("courses/<slug:slug>/enroll/", views.api_course_enroll),

    # Lessons & Assignments
    path("lessons/<int:lesson_id>/", views.api_lesson_detail),
    path("lessons/<int:lesson_id>/exercise/", views.api_lesson_toggle_exercise),
    path("lessons/<int:lesson_id>/quiz/", views.api_lesson_submit_quiz),
    path("lessons/<int:lesson_id>/complete/", views.api_lesson_complete),
    path("assignments/", views.api_assignments),
    path("assignments/<int:lesson_id>/submit/", views.api_assignment_submit),

    # Portfolio & Studio
    path("artworks/", views.api_artworks),
    path("artworks/upload/", views.api_artwork_upload),
    path("artworks/<int:artwork_id>/", views.api_artwork_detail),
    path("artworks/<int:artwork_id>/ai-feedback/", views_extra.api_artwork_ai_feedback),

    # Comparison, Progress, Practice, Skills
    path("comparisons/", views_extra.api_comparisons),
    path("comparisons/<int:comp_id>/", views_extra.api_comparison_delete),
    path("progress/", views_extra.api_progress),
    path("practice/log/", views_extra.api_practice_log),
    path("skills/", views_extra.api_skills),

    # Journal & Challenges
    path("journal/", views_extra.api_journal),
    path("journal/<int:entry_id>/", views_extra.api_journal_delete),
    path("challenges/", views_extra.api_challenges),
    path("challenges/<int:challenge_id>/submit/", views_extra.api_challenge_submit),

    # Guides, History, Reports, Profile
    path("materials/", views_extra.api_materials),
    path("history/", views_extra.api_history),
    path("reports/monthly/", views_extra.api_monthly_report),
    path("reports/monthly/pdf/", views_extra.api_monthly_report_pdf),
    path("profile/", views_extra.api_profile),

    # Admin Dashboard
    path("admin/overview/", views_extra.api_admin_overview),
    path("admin/mediums/", views_extra.api_admin_create_medium),
    path("admin/courses/", views_extra.api_admin_create_course),
    path("admin/lessons/", views_extra.api_admin_create_lesson),
    path("admin/submissions/<int:submission_id>/review/", views_extra.api_admin_review_submission),

    # Interactive Step-by-Step LMS
    path("lessons/<int:lesson_id>/steps/", views_lms.api_lesson_steps),
    path("steps/<int:step_id>/complete/", views_lms.api_step_complete),
    path("steps/<int:step_id>/submit/", views_lms.api_step_submit),
    path("admin/lms/", views_lms.api_admin_lms_tree),
    path("admin/courses/<int:course_id>/edit/", views_lms.api_admin_edit_course),
    path("admin/courses/<int:course_id>/modules/", views_lms.api_admin_add_module),
    path("admin/lessons/<int:lesson_id>/video/", views_lms.api_admin_edit_lesson_video),
    path("admin/lessons/<int:lesson_id>/steps/", views_lms.api_admin_create_step),
    path("admin/steps/<int:step_id>/", views_lms.api_admin_edit_step),
    path("admin/step-submissions/<int:submission_id>/review/", views_lms.api_admin_review_step_submission),
]
