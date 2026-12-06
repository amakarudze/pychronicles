
from datetime import datetime

import requests

from django.conf import settings


def footer_context(request):
    return {"copyright_year": datetime.today().year}


def tags_context(request):
    tags = []
    try:
        tags_response = requests.get(
            f"{settings.BLOG_API}/tags/",
            timeout=5,
        )
        tags_response.raise_for_status()
        tags = tags_response.json()
    except requests.RequestException:
        pass

    return {"tags": tags}


def blog_context(request):
    featured_posts = []
    recent_posts = []

    try:
        response = requests.get(
            f"{settings.BLOG_API}/posts/",
            timeout=5,
        )
        response.raise_for_status()

        data = response.json()
        posts = data.get("results", []) if isinstance(data, dict) else data
         
        featured_posts = [
            post for post in posts
            if post.get("featured")
        ]

        featured_post = featured_posts[0]
        featured_posts = featured_posts[1:3]

        recent_posts = [
            post for post in posts
            if not post.get("featured")
        ][:3]

    except requests.RequestException:
        pass

    return {
        "featured_post": featured_post,
        "featured_posts": featured_posts,
        "recent_posts": recent_posts,
    }
