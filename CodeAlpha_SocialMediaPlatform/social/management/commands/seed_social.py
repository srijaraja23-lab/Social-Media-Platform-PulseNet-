from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from social.models import Comment, Follow, Like, Post, Profile


SEED_USERS = [
    ("alex", "Alex", "Rivera", "alex@pulsenet.local", "Full-stack developer building clean web apps with Django & JS.", "Bengaluru, India", "#4f46e5"),
    ("maya", "Maya", "Kapoor", "maya@pulsenet.local", "UI/UX designer obsessed with crisp typography & micro-interactions.", "Mumbai, India", "#e11d48"),
    ("rohan", "Rohan", "Verma", "rohan@pulsenet.local", "Backend engineer & open-source contributor. Coffee fueled.", "Delhi, India", "#059669"),
    ("priya", "Priya", "Nair", "priya@pulsenet.local", "CS student documenting my #CodeAlpha internship journey.", "Kochi, India", "#0ea5e9"),
    ("sam", "Sam", "Patel", "sam@pulsenet.local", "Product builder sharing notes on Python, APIs, and shipping fast.", "Pune, India", "#d97706"),
]

SEED_POSTS = [
    ("alex", "Just wrapped up my e-commerce store and social media platform for the CodeAlpha Full Stack Internship! Django + SQLite + clean Vanilla JS makes shipping super fast."),
    ("maya", "Design tip of the day: generous whitespace and consistent border-radius will elevate almost any dashboard instantly. Less clutter = happier users."),
    ("rohan", "Always compute order totals and stock updates inside a database transaction (`transaction.atomic`) on the backend. Never trust prices coming from the client!"),
    ("priya", "Day 12 of learning full-stack dev: finally got AJAX like/unlike and follow toggles working smoothly with CSRF tokens and zero page reloads."),
    ("sam", "What is everyone building this weekend? Drop your project link or stack below!"),
    ("maya", "Experimenting with soft indigo + sky accents on a crisp light surface for our new community feed layout. Loving how calm it feels."),
]


class Command(BaseCommand):
    help = "Seed PulseNet with sample users, profiles, follows, posts, comments, and likes."

    def handle(self, *args, **options):
        users = {}
        for username, first, last, email, bio, location, color in SEED_USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"first_name": first, "last_name": last, "email": email},
            )
            if created:
                user.set_password("demo12345")
                user.save()
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.bio = bio
            profile.location = location
            profile.avatar_color = color
            profile.save()
            users[username] = user

        # Admin account
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@pulsenet.local", "admin12345")

        # Follow graph
        follow_pairs = [
            ("alex", "maya"),
            ("alex", "rohan"),
            ("alex", "priya"),
            ("maya", "alex"),
            ("maya", "priya"),
            ("rohan", "alex"),
            ("priya", "alex"),
            ("priya", "maya"),
            ("sam", "alex"),
            ("sam", "rohan"),
        ]
        for follower_name, following_name in follow_pairs:
            Follow.objects.get_or_create(
                follower=users[follower_name], following=users[following_name]
            )

        # Only create seed posts if DB has none yet
        if not Post.objects.exists():
            created_posts = []
            for author_name, content in SEED_POSTS:
                created_posts.append(Post.objects.create(author=users[author_name], content=content))

            # Sample likes
            like_pairs = [
                (0, "maya"), (0, "rohan"), (0, "priya"), (0, "sam"),
                (1, "alex"), (1, "priya"),
                (2, "alex"), (2, "sam"),
                (3, "alex"), (3, "maya"), (3, "rohan"),
                (4, "alex"),
                (5, "priya"), (5, "alex"),
            ]
            for post_idx, liker_name in like_pairs:
                Like.objects.get_or_create(user=users[liker_name], post=created_posts[post_idx])

            # Sample comments
            Comment.objects.create(
                post=created_posts[0],
                author=users["maya"],
                content="Congrats Alex! The UI looks super clean and responsive.",
            )
            Comment.objects.create(
                post=created_posts[0],
                author=users["rohan"],
                content="Nice work keeping the backend architecture modular.",
            )
            Comment.objects.create(
                post=created_posts[3],
                author=users["alex"],
                content="Getting fetch + CSRF right is a huge milestone. Keep going!",
            )
            Comment.objects.create(
                post=created_posts[4],
                author=users["priya"],
                content="Working on my PulseNet demo video for LinkedIn this weekend!",
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {User.objects.count()} users and {Post.objects.count()} posts. "
                "Demo login: alex / demo12345 (Admin: admin / admin12345)"
            )
        )
