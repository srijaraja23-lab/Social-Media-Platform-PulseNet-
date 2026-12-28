from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timesince import timesince
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, ProfileForm, RegisterForm
from .models import Comment, Follow, Like, Post, Profile


def _is_ajax(request):
    return request.headers.get("X-Requested-With") == "XMLHttpRequest" or (
        "application/json" in request.headers.get("Accept", "")
    )


def _annotate_posts(queryset, user):
    posts = list(
        queryset.select_related("author", "author__profile")
        .prefetch_related("comments__author", "comments__author__profile")
        .annotate(
            total_likes=Count("likes", distinct=True),
            total_comments=Count("comments", distinct=True),
        )
    )
    liked_ids = set()
    following_ids = set()
    if user.is_authenticated and posts:
        post_ids = [p.id for p in posts]
        author_ids = [p.author_id for p in posts]
        liked_ids = set(
            Like.objects.filter(user=user, post_id__in=post_ids).values_list(
                "post_id", flat=True
            )
        )
        following_ids = set(
            Follow.objects.filter(
                follower=user, following_id__in=author_ids
            ).values_list("following_id", flat=True)
        )
    for post in posts:
        post.is_liked = post.id in liked_ids
        post.is_following_author = post.author_id in following_ids
    return posts


@login_required
def feed_view(request):
    following_ids = list(
        Follow.objects.filter(follower=request.user).values_list("following_id", flat=True)
    )
    feed_qs = Post.objects.filter(
        Q(author=request.user) | Q(author_id__in=following_ids)
    ).order_by("-created_at")

    posts = _annotate_posts(feed_qs, request.user)
    return render(
        request,
        "social/feed.html",
        {
            "posts": posts,
            "post_form": PostForm(),
            "comment_form": CommentForm(),
            "active_nav": "feed",
        },
    )


def explore_view(request):
    posts = _annotate_posts(Post.objects.all().order_by("-created_at"), request.user)
    return render(
        request,
        "social/explore.html",
        {
            "posts": posts,
            "post_form": PostForm() if request.user.is_authenticated else None,
            "comment_form": CommentForm(),
            "active_nav": "explore",
        },
    )


@login_required
def search_view(request):
    query = request.GET.get("q", "").strip()
    users = []
    posts = []
    following_ids = set(
        Follow.objects.filter(follower=request.user).values_list("following_id", flat=True)
    )
    if query:
        users = list(
            User.objects.filter(
                Q(username__icontains=query)
                | Q(first_name__icontains=query)
                | Q(last_name__icontains=query)
                | Q(profile__bio__icontains=query)
            )
            .select_related("profile")
            .annotate(followers_count=Count("followers_rel"))
            .distinct()
        )
        for u in users:
            u.is_followed = u.id in following_ids
        posts = _annotate_posts(
            Post.objects.filter(
                Q(content__icontains=query) | Q(author__username__icontains=query)
            ).order_by("-created_at"),
            request.user,
        )

    return render(
        request,
        "social/search.html",
        {
            "query": query,
            "users": users,
            "posts": posts,
            "comment_form": CommentForm(),
            "active_nav": "search",
        },
    )


@login_required
@require_POST
def create_post(request):
    form = PostForm(request.POST, request.FILES)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Your post is live!")
    else:
        for err_list in form.errors.values():
            for err in err_list:
                messages.error(request, err)
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER")
    if next_url and next_url.startswith("/"):
        return redirect(next_url)
    return redirect("social:feed")


def post_detail(request, post_id):
    post_qs = Post.objects.filter(id=post_id)
    posts = _annotate_posts(post_qs, request.user)
    if not posts:
        return get_object_or_404(Post, id=post_id)
    return render(
        request,
        "social/post_detail.html",
        {
            "post": posts[0],
            "comment_form": CommentForm(),
            "active_nav": "explore",
        },
    )


@login_required
@require_POST
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        messages.error(request, "You can only delete your own posts.")
        return redirect(post.get_absolute_url())
    post.delete()
    messages.info(request, "Post deleted.")
    return redirect("social:feed")


@login_required
@require_POST
def toggle_like(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    existing = Like.objects.filter(user=request.user, post=post).first()
    if existing:
        existing.delete()
        liked = False
    else:
        Like.objects.create(user=request.user, post=post)
        liked = True
    count = post.likes.count()
    if _is_ajax(request):
        return JsonResponse({"ok": True, "liked": liked, "likes_count": count})
    next_url = request.META.get("HTTP_REFERER")
    if next_url and next_url.startswith("/"):
        return redirect(next_url)
    return redirect(post.get_absolute_url())


@login_required
@require_POST
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        if _is_ajax(request):
            profile = request.user.profile
            return JsonResponse(
                {
                    "ok": True,
                    "comments_count": post.comments.count(),
                    "comment": {
                        "id": comment.id,
                        "author": request.user.username,
                        "display_name": profile.display_name,
                        "initials": profile.initials,
                        "avatar_color": profile.avatar_color,
                        "avatar_url": profile.avatar.url if profile.avatar else "",
                        "profile_url": profile.get_absolute_url(),
                        "content": comment.content,
                        "time_ago": f"{timesince(comment.created_at)} ago",
                        "delete_url": f"/comments/{comment.id}/delete/",
                    },
                }
            )
        messages.success(request, "Comment added.")
    else:
        if _is_ajax(request):
            return JsonResponse({"ok": False, "error": "Comment cannot be empty."}, status=400)
        messages.error(request, "Comment cannot be empty.")

    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER")
    if next_url and next_url.startswith("/"):
        return redirect(next_url)
    return redirect(post.get_absolute_url())


@login_required
@require_POST
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    post = comment.post
    if comment.author != request.user and post.author != request.user:
        messages.error(request, "You do not have permission to delete this comment.")
        return redirect(post.get_absolute_url())
    comment.delete()
    messages.info(request, "Comment removed.")
    next_url = request.META.get("HTTP_REFERER")
    if next_url and next_url.startswith("/"):
        return redirect(next_url)
    return redirect(post.get_absolute_url())


def profile_view(request, username):
    profile_user = get_object_or_404(User.objects.select_related("profile"), username=username)
    profile, _ = Profile.objects.get_or_create(user=profile_user)
    posts = _annotate_posts(
        Post.objects.filter(author=profile_user).order_by("-created_at"), request.user
    )
    followers_count = Follow.objects.filter(following=profile_user).count()
    following_count = Follow.objects.filter(follower=profile_user).count()
    is_following = (
        request.user.is_authenticated
        and request.user != profile_user
        and Follow.objects.filter(follower=request.user, following=profile_user).exists()
    )
    return render(
        request,
        "social/profile.html",
        {
            "profile_user": profile_user,
            "profile": profile,
            "posts": posts,
            "followers_count": followers_count,
            "following_count": following_count,
            "is_following": is_following,
            "comment_form": CommentForm(),
            "active_nav": "profile" if request.user == profile_user else "",
        },
    )


@login_required
@require_POST
def toggle_follow(request, username):
    target = get_object_or_404(User, username=username)
    if target == request.user:
        if _is_ajax(request):
            return JsonResponse({"ok": False, "error": "You cannot follow yourself."}, status=400)
        messages.warning(request, "You cannot follow yourself.")
        return redirect("social:profile", username=username)

    existing = Follow.objects.filter(follower=request.user, following=target).first()
    if existing:
        existing.delete()
        following = False
    else:
        Follow.objects.create(follower=request.user, following=target)
        following = True

    followers_count = Follow.objects.filter(following=target).count()
    if _is_ajax(request):
        return JsonResponse(
            {"ok": True, "following": following, "followers_count": followers_count}
        )
    next_url = request.META.get("HTTP_REFERER")
    if next_url and next_url.startswith("/"):
        return redirect(next_url)
    return redirect("social:profile", username=username)


@login_required
def edit_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated!")
            return redirect("social:profile", username=request.user.username)
    else:
        form = ProfileForm(instance=profile)
    return render(request, "social/edit_profile.html", {"form": form, "active_nav": "profile"})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("social:feed")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to PulseNet, @{user.username}!")
            return redirect("social:explore")
    else:
        form = RegisterForm()
    return render(request, "social/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("social:feed")
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        for field in form.fields.values():
            field.widget.attrs.setdefault("class", "input")
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, f"Welcome back, @{form.get_user().username}!")
            next_url = request.GET.get("next") or request.POST.get("next")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return redirect("social:feed")
    else:
        form = AuthenticationForm()
        for field in form.fields.values():
            field.widget.attrs.setdefault("class", "input")
    return render(request, "social/login.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("social:login")
