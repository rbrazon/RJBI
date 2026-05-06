Hustle Street — Backend
A Python backend for Hustle Street, a side-hustle / job marketplace covering both:
Independent path — freelance, project-based gigs (commissions, TikTok affiliate, VAs, etc.)
Dependent path — company gigs (barista, call center, etc.)
Built with Flask + SQLAlchemy. Single-file SQLite by default; swap `DATABASE_URL` for Postgres in production.
---
Quick start
```bash
pip install -r requirements.txt
cp .env.example .env
python seed.py     # creates hustle_street.db with sample users + hustles
python app.py      # http://127.0.0.1:5000
```
Test users (password for all: `password123`):
Email	Role
`ral@example.com`	Independent hustler (artist)
`bea@example.com`	Dependent jobseeker (barista)
`hr@kapehouse.example`	Verified employer
`joel@example.com`	Client
---
Project layout
```
.
├── app.py              # Flask entry point + create_app()
├── config.py           # env-driven settings
├── extensions.py       # db, jwt, bcrypt, cors, migrate (shared instances)
├── models.py           # all SQLAlchemy models
├── utils.py            # haversine, pagination, validators
├── seed.py             # creates DB + sample data
├── requirements.txt
├── .env.example
└── routes/
    ├── auth.py             # register / login / me
    ├── users.py            # profile, portfolio, resume, availability, AI path test
    ├── hustles.py          # CRUD + search + service radar + flash tasks
    ├── applications.py     # apply / accept / reject / withdraw
    ├── bookings.py         # active gigs (complete / cancel)
    ├── reviews.py          # two-way blind reviews
    ├── payments.py         # payment tracker w/ downpayment
    ├── calendar_routes.py  # commission slots + milestones
    ├── feed.py             # daily opportunities feed
    ├── reports.py          # scam reports + employer verification
    ├── notifications.py    # in-app notifications
    └── tips.py             # interview tips, tiktok affiliate steps, tutorials
```
---
Feature → endpoint map
Every feature from the plan has a home in the API:
Core features
Plan	Endpoint(s)
1. Ratings + Two-Way Blind Reviews	`POST /api/bookings/<id>/reviews`, `GET /api/users/<id>/reviews`
2. Emails / Contact / Address	Stored on `User`; returned by `GET /api/auth/me` (full) and `GET /api/users/<id>` (public subset)
3. Search Bar	`GET /api/hustles?q=...`
4. Service Radar	`GET /api/hustles/radar?lat=&lng=&radius_km=`
5. Flash Task	`GET /api/hustles/flash` (also surfaces in daily feed)
Independent
Plan	Endpoint(s)
6. Resume / Portfolio Interrogation	`POST /api/users/me/portfolio`, `GET /api/users/<id>/portfolio`
7. Payment Tracker (downpayment)	`GET/POST /api/bookings/<id>/payments`, `POST /api/payments/<id>/mark-paid`
8. Commission Slot Manager (calendar)	`GET /api/users/<id>/commission-slots`, `POST/PATCH/DELETE /api/me/commission-slots`
Dependent
Plan	Endpoint(s)
1. Time availability	`POST /api/users/me/availability`, `GET /api/users/<id>/availability`
2. Resume	`PUT /api/users/me/resume`, `GET /api/users/<id>/resume`
3. Interview Tips	`GET /api/tips/interview?role=barista
Engagement
Plan	Endpoint
Daily Opportunities Feed	`GET /api/feed/daily`
Automated Milestone Reminders	`POST /api/bookings/<id>/milestones`, `POST /api/milestones/check-reminders` (cron hook)
Security
Plan	Endpoint
Verified Employers Badge	`POST /api/employer/request-verification`; flag returned on user objects as `is_verified_employer`
Scam Detection / Report	`POST /api/reports`, `GET /api/reports/mine`
Optional add-ons
Plan	Endpoint
AI personality / path recommendation	`POST /api/users/me/recommend-path`
Independent tutorials	`GET /api/tips/tutorials?pathway=independent`
TikTok affiliate steps	`GET /api/tips/tiktok-affiliate`
---
Auth
JWT-based. After register/login you get a `token`; send it on protected calls as:
```
Authorization: Bearer <token>
```
---
Two-Way Blind Review behavior
When a booking is marked `completed`, both client and hustler are nudged to leave a review.
A review is stored with `is_revealed=False` and stays hidden from everyone except the reviewer themself.
Reviews flip to revealed when either:
The other party submits their review, or
14 days pass since the first review (auto-reveal grace period — see `REVEAL_GRACE_DAYS` in `routes/reviews.py`).
This prevents retaliation and matches the spec from the plan.
---
Service Radar
`GET /api/hustles/radar?lat=14.55&lng=121.05&radius_km=5`
Uses haversine distance. To keep things fast, a bounding-box pre-filter runs in SQL before
the precise distance check in Python. Each result includes a `distance_km` field, sorted
nearest-first.
You can also pass `?user_id=<id>` to use a saved location instead of supplying lat/lng.
---
Going to production
Swap SQLite for Postgres (just change `DATABASE_URL`).
Move `tips.py` constants into a CMS or DB table so non-devs can edit.
Wire `POST /api/milestones/check-reminders` to a real scheduler (cron, APScheduler, Celery).
Replace `recommend_path` heuristic with a proper trained classifier when you have data.
Add S3 / Cloudinary for resume PDF + avatar uploads.
Add admin endpoints behind a real role check for resolving scam reports & verifying employers.
