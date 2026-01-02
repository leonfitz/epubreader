from django.db import models
from django.contrib.auth.models import AbstractUser
import datetime


# Create your models here.

class Book(models.Model):
    id = models.BigAutoField(primary_key=True)
    file = models.FileField()
    booktitle = models.CharField(max_length=100)
    author = models.CharField(max_length=100, blank=True, null=False, default="")
    category = models.CharField(max_length=100, blank=True, null=False, default="")
    timestamp = models.DateTimeField(auto_now_add=True)
    cover = models.CharField(max_length=100, blank=True, null=False, default="display/ebooks/reader/static/reader/No_Cover.jpg")
    creator = models.CharField(max_length=100, blank=True, null=False, default="")
    title = models.CharField(max_length=100, blank=True, null=False, default="")
    language = models.CharField(max_length=100, blank=True, null=False, default="")

    def get_id(self):
        return self.id

    def __str__(self):
        return f"{self.author} - {self.booktitle}"

class Note(models.Model):
    id = models.BigAutoField(primary_key=True)
    book = models.ForeignKey('Book', on_delete=models.CASCADE)
    text = models.CharField(max_length=1000)
    timestamp = models.DateTimeField(auto_now_add=True)
    tags = models.ManyToManyField('Tag', blank=True)


class Tag(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=50)

def get_upload_to(instance, filename):
    return f"images/{instance.book.get_id()}/{filename}"

class Image(models.Model):
    book = models.ForeignKey('Book', on_delete=models.CASCADE)
    file = models.FileField(upload_to=get_upload_to)