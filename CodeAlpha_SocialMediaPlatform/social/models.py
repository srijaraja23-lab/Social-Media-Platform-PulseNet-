from django.conf import settings
from django.db import models
from django.urls import reverse

AVATAR_COLORS = [
    ("#4f46e5", "Indigo"),
    ("#0ea5e9", "Sky"),
    ("#e11d48", "Rose"),
    ("#059669", "Emerald"),
    ("#d97706", "Amber"),
    ("#7c3aed", "Violet"),
]


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    bio = models.TextField(max_length=280, blank=True)
    location = models.CharField(max_length=80, blank=True)
    website = models.URLField(blank=True)
    avatar_color = models.CharField(
        max_length=12, choices=AVATAR_COLORS, default="#4f46e5"
    )
    avatar = models.FileField(upload_to="avatars/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"@{self.user.username}"

    @property
    def initials(self):
        full = self.user.get_full_name().strip()
        if full:
            parts = full.split()
            return "".join(p[0] for p in parts[:2]).upper()
        return self.user.username[:2].upper()

    @property
    def display_name(self):
        return self.user.get_full_name().strip() or self.user.username

    def get_absolute_url(self):
        return reverse("social:profile", kwargs={"username": self.user.username})


class Post(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="posts"
    )
    content = models.TextField(max_length=1000)
    image = models.FileField(upload_to="posts/", blank=True, null=True)
    image_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.author.username}: {self.content[:40]}"

    def get_absolute_url(self):
        return reverse("social:post_detail", kwargs={"post_id": self.id})

    @property
    def media_src(self):
        if self.image:
            return self.image.url
        return self.image_url or ""

    @property
    def likes_count(self):
        return self.likes.count()

    @property
    def comments_count(self):
        return self.comments.count()


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comments"
    )
    content = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.author.username} on #{self.post_id}: {self.content[:30]}"


class Like(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="likes"
    )
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "post"], name="unique_user_post_like")
        ]

    def __str__(self):
        return f"{self.user.username} likes #{self.post_id}"


class Follow(models.Model):
    follower = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="following_rel"
    )
    following = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="followers_rel"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["follower", "following"], name="unique_follow_pair"
            )
        ]

    def __str__(self):
        return f"{self.follower.username} -> {self.following.username}"
