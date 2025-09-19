from django.contrib import admin
from .models import Book, Note, Tag, Image

# Register your models here.
admin.site.register(Book)
admin.site.register(Note)
admin.site.register(Tag)
admin.site.register(Image)