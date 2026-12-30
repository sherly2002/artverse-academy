# ARTVERSE — The Ultimate Art Academy

A complete, full-stack online art university web application built with **Django**, **SQLite / PostgreSQL-ready ORM**, **pure-Python PDF 1.4 reporting**, **dynamic monochrome SVG teaching plates**, **multi-layer HTML5 Canvas Practice Studio**, and an **editorial black-and-white SPA frontend** covering all **22 application pages**.

## Included Curriculum (Seeded & Expandable)
- **68 Art Mediums** across Drawing (13), Painting (11), Traditional & Decorative (15), Digital Art (14), and Other Art Disciplines (15) — expandable via the Admin Dashboard.
- **Complete Art Fundamentals** course (all 24 essential principles).
- **Portrait Master Academy** (all 19 portrait construction & realism lessons).
- **22 Specialized Art Courses** (Realistic Portrait, Hyperrealism, Anatomy, Figure, Eye/Nose/Lip/Ear/Hair, Landscape, Still Life, Animal, Wildlife, Botanical, Architectural, Fashion, Abstract, Classical, Contemporary, Perspective, Composition).
- **92 Courses & 708 Lessons** structured across **7 Progressive Levels** (Level 1 – Absolute Beginner → Level 7 – Professional Mastery).
- **12 Materials & Tools Guides**, **16 Art History Entries** (Movements, Masters & Traditional Cultures), **12 Daily & Weekly Challenges**, and **11 Dynamic Achievements**.

## Quick Start
```bash
cd C:\Users\DELL\.gemini\antigravity\scratch\artverse
python manage.py migrate
python manage.py seed_artverse
python manage.py runserver
```
Open `http://127.0.0.1:8000` in your browser.

### Optional Admin Login
- **Username:** `admin`
- **Password:** `artverse-admin`

*(New student accounts always start honestly at Level 1 with 0% progress — zero fabricated stats.)*

## PostgreSQL Support
Set the `DATABASE_URL` environment variable before running migrations:
```bash
set DATABASE_URL=postgresql://user:password@localhost:5432/artverse
python manage.py migrate
python manage.py seed_artverse
```

## Key Technical Highlights
- **Sequential Lesson Unlocking**: Enforced on the backend (`/api/lessons/<id>/`). Completed lessons remain revisitable anytime.
- **Interactive Practice Studio**: Multi-layer HTML5 Canvas with Pencil, Charcoal, Brush, Ink Pen, Eraser, Line/Ellipse/Rect, custom palette, undo/redo, zoom, Rule-of-Thirds/Loomis/Transfer grids, reference image overlay, session timer, PNG export, and direct portfolio save.
- **Non-Destructive Portfolio Versioning**: Uploading a revision creates `v2`, `v3`, etc. linked to the parent artwork without ever overwriting prior versions.
- **AI-Assisted Feedback vs Verified Teacher Assessment**: Clearly labeled separation; browser canvas computes real luminance histogram, dynamic range, contrast std dev, dark/mid/light split, edge density, balance, and reference comparison deltas.
- **Pure-Python PDF Reports**: `/api/reports/monthly/pdf/?year=YYYY&month=MM` generates real valid PDF 1.4 reports containing real DB metrics, skill bars, weak areas, and next month's goals.
- **Light & Dark Themes**: Persisted per student profile.
