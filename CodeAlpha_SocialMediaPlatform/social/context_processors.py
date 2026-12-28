from django.contrib.auth.models import User
from django.db.models import Count

from .models import Follow


def sidebar_data(request):
    if not request.user.is_authenticated:
        return {"suggested_users": [], "following_ids": set()}

    following_ids = set(
        Follow.objects.filter(follower=request.user).values_list("following_id", flat=True)
    )
    suggested_users = (
        User.objects.exclude(id=request.user.id)
        .exclude(id__in=following_ids)
        .select_related("profile")
        .annotate(followers_count=Count("followers_rel"))
        .order_by("-followers_count", "username")[:5]
    )
    return {
        "suggested_users": suggested_users,
        "following_ids": following_ids,
    }
