from django.urls import path

from . import views


urlpatterns = [
    path("", views.HomePageView.as_view(), name="home"),
    path("about/", views.AboutPageView.as_view(), name="about"),
    path("blog/", views.BlogPageView.as_view(), name="blog"),
    path("post_detail/<slug:slug>/", views.BlogDetailView.as_view(), name="post_detail"),
    path("contact/", views.ContactPageView.as_view(), name="contact"),
    path("software/", views.SoftwarePageView.as_view(), name="software"),
    path("speaking/", views.SpeakingPageView.as_view(), name="speaking"),
]
