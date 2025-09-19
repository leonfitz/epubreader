from django.urls import path
from django.urls import re_path
from . import views

app_name = "reader"

urlpatterns = [
    path("", views.booklist, name="booklist"),
    path("upload", views.index, name="index"),
    re_path(r'^display/(?P<file>.+)/$', views.display_file, name='display'),
    path("booklist", views.booklist, name="booklist"),
    path("notes", views.notes, name="notes"),
    path("notes/book/<int:book>", views.notes, name="notes_book"),
    path("notes/<str:tag>", views.notes, name="notes_tag"),
    path("images", views.images, name="images"),
    path("images/<int:book>", views.imageview, name="imageview"),

    #API Routes
    path("savenote", views.save_note, name="savenote")
]