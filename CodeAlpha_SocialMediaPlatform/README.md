# CodeAlpha_SocialMediaPlatform — PulseNet

A full-stack **Mini Social Media Platform** built for **CodeAlpha Full Stack Development Internship — Task 2**.

## Features
- **User Profiles**: Custom profiles with avatar photo upload or color-coded initials avatar, bio, location, website, follower/following counts, and edit profile page.
- **Posts & Comments**: Create posts with text and optional image upload (validated, no Pillow required) or image URL. View post details, add comments asynchronously with AJAX (`fetch`), and delete your own posts/comments.
- **Like & Follow System**: Instant AJAX like/unlike toggles and follow/unfollow buttons across feeds, profiles, search results, and the "Who to follow" sidebar.
- **Feeds & Discovery**: Personalized **Home Feed** (your posts + users you follow), **Explore** feed (all posts), and **Search** across users and posts.
- **Authentication**: User registration, login, and POST-based logout with auto-created profiles via Django signals.
- **Admin Panel**: Manage users, profiles, posts, comments, likes, and follows at `/admin/`.

## Tech Stack
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (`fetch` API)
- **Backend**: Django (Python)
- **Database**: SQLite (`db.sqlite3`)

## Quick Start (Windows)
Double-click `run.bat`, or run in terminal:

```bash
cd CodeAlpha_SocialMediaPlatform
python -m pip install -r requirements.txt
python manage.py makemigrations social
python manage.py migrate
python manage.py seed_social
python manage.py runserver
```

Open **http://127.0.0.1:8000** in your browser.

## Demo Accounts (created by `seed_social`)
| Username | Password | Role |
| --- | --- | --- |
| `alex` | `demo12345` | Demo User |
| `maya` | `demo12345` | Demo User |
| `rohan` | `demo12345` | Demo User |
| `priya` | `demo12345` | Demo User |
| `sam` | `demo12345` | Demo User |
| `admin` | `admin12345` | Admin |
