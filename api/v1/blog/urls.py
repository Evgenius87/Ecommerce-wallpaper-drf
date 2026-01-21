from django.urls import path
from api.v1.blog.views.blog_views import BlogListView, BlogDetailView, TagListView

urlpatterns = [
    path("tag/", TagListView.as_view(), name="tag_list"),
    path("posts/", BlogListView.as_view(), name="blog_list"),
    path("posts/<int:id>/", BlogDetailView.as_view(), name="post_detail"),
]
