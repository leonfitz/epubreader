from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction
from .models import *
from django.forms import ModelForm
from django import forms
from django.http import JsonResponse
import json
from django.core.files.uploadedfile import SimpleUploadedFile
import ebooklib
from ebooklib import epub
from itertools import chain
import re
from datetime import date
from django.db.models import Q
from lxml import etree
import lxml
import os
from django.core.files.base import ContentFile
from pathlib import Path
from django.http import FileResponse
from django.contrib import messages
from pypdf import PdfReader


# Create your views here.

class BookForm(ModelForm):
    class Meta:
        model = Book
        fields = ["file", "booktitle", "author", "category"]
    file = forms.FileField(label="Upload Epub File here:")
    booktitle = forms.CharField(label="Title of the book:")
    author = forms.CharField(label="Optional: Name one author of the book:", required=False)
    category = forms.CharField(label="Optional: Add a category to the book", required=False)
    

def index(request):
    if request.method == "POST":
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            with transaction.atomic():
                try:
                    new_title = form.cleaned_data["booktitle"]
                    new_author = form.cleaned_data["author"]
                    new_category = form.cleaned_data["category"]
                    new_file = request.FILES["file"]
                    new_book = Book(booktitle=new_title, author=new_author, category=new_category, file=new_file)
                    new_book.save()


                    file_path = new_book.file.path

                    if file_path.endswith(".epub"):
                        book = epub.read_epub(file_path)
                        images = book.get_items_of_type(ebooklib.ITEM_IMAGE)
                        cover = book.get_items_of_type(ebooklib.ITEM_COVER)
                        if cover:
                            for cover1 in cover:
                                cover_path = os.path.normpath(cover1.file_name)
                                cover_path = f"display/images/{new_book.id}/{cover_path}"
                                new_book.cover = cover_path
                                new_book.save()
                        cover_new = book.get_items_of_type(ebooklib.ITEM_COVER)
                        all_images = chain(cover_new, images)
                        for image in all_images:
                            name = os.path.normpath(image.file_name)

                            new_image_object = Image(book=new_book)
                            with ContentFile(image.get_content()) as content_file:
                                new_image_object.file.save(name, content_file, save=False)
                                new_image_object.save()
                        creator = book.get_metadata('DC', 'creator')
                        if creator[0]:
                            new_book.creator = creator[0]
                        title = book.get_metadata('DC', 'title')
                        if title[0]:
                            new_book.title = title[0]
                        language = book.get_metadata('DC', 'language')
                        if language[0]:
                            new_book.language = language[0]
                        new_book.save()
                    if file_path.endswith(".pdf"):
                        reader = PdfReader(file_path)
                        meta = reader.xmp_metadata
                        #rest, creator = meta.dc_creator.split(":")
                        #new_book.creator = creator.strip("")
                        creator = meta.dc_creator[0]
                        title = meta.dc_title["x-default"]
                        #title = meta.dc_title
                        language = meta.dc_language
                        print("HERE:", creator, title, language)

                    messages.success(request, "Your book was successfully uploaded")
                    return HttpResponseRedirect("/booklist")
                # making sure no unused files remain after unsuccessful upload attempts
                except Exception as e:
                    if "new_book" in locals():
                        if new_book.file and os.path.exists(new_book.file.path):
                            os.remove(new_book.file.path)
                    messages.error(request, f"Error while uploading book: {e} Please try again.")

    else:
        form = BookForm()
    return render(request, "index.html", {"form": form})


def booklist(request):
    books = Book.objects.all().order_by("-timestamp")
    text = "All your books"
    if request.method == "POST":
        author = request.POST.get("author")
        category = request.POST.get("category")
        filter_conditions = Q()
        
        if author:
            filter_conditions &= Q(author=author)
        if category:
            filter_conditions &= Q(category=category)
        
        books = Book.objects.filter(filter_conditions)
        text = "Your selected books"

        
    authors = {book.author for book in Book.objects.all() if book.author}
    categories = {book.category for book in Book.objects.all() if book.category}
    dc_keys = [
        "title", "creator", "identifier", "language",
        "publisher", "description", "date", "subject", "rights"
        ]

    datalist = []
    for book in books:
        metadata = {}
        if book.file.path.endswith(".epub"):

            readbook = epub.read_epub(book.file.path)
            for key in dc_keys:
                values = readbook.get_metadata('DC', key)
                if values:   # only store if exists
                    metadata[key] = values
                    datalist.append(metadata)
    
    
    return render(request, "list.html", {"books": books, "authors": authors, "categories": categories, "text": text, "datalist": datalist })


def display_file(request, file):
    if file.isdecimal():
        try:
            current_book = Book.objects.get(pk=file)
            file_path = current_book.file.path
            print(file_path)
        # serving error page if variable file is a number which is not a valid Book ID
        except Exception as e:
            return render(request, "errorpage.html", {"text": "There is no book in your library matching this ID. You can see the assigned IDs below the respective title in your booklist.", "error": e })
        

        if file_path.endswith(".pdf"):
            try:
                return FileResponse(open(file_path, 'rb'), content_type='application/pdf')
            except FileNotFoundError:
                raise Http404()


        try:
            book = epub.read_epub(file_path)
        except Exception as e:
            return render(request, "errorpage.html", {"text": "There is no book in your library matching this ID. You can see the assigned IDs below the respective title in your booklist.", "error": e })
    
        # get CSS of the book
        styles = book.get_items_of_type(ebooklib.ITEM_STYLE)
        style = ""

        for sty in styles:
            try:
                css = sty.get_content()
                stylex = css.decode("utf-8")
                style = f"{style}{stylex}"
            except Exception as e:
                print(f"An error occurred while processing the style/css of the book:{e}")
                continue

        # get the HTML content
        items = book.get_items_of_type(ebooklib.ITEM_DOCUMENT)
        content = []
        
        BASE_DIR = Path(__file__).resolve().parent.parent

        for item in items:
            try:
                html = item.get_body_content()
                html = html.decode("utf-8")
                tree = lxml.html.fromstring(html)

                new_images = tree.xpath("//img[@src]")
                for image in new_images:
                    try:
                        src = image.get("src")
                        src = src.removeprefix("../")
                        new_src = f"images/{file}/{src}"
                        image.set("src", new_src)
                    # continuing the view although an HTML source attribute couldn't be changed
                    except Exception as e:
                        print(f"An error occurred while changing img src attributes:{e}")
                        continue
                
                html_string = etree.tostring(tree, pretty_print=True, method="html").decode("utf-8")
                
                content.append(html_string)
            # continuing the view although there was a problem with one of the html files of the book
            except Exception as e:
                print(f"An error occurred while processing the html content of the book:{e}")
                continue
        return render(request, "display.html", {"content": content, "style": style, "ebookid": file, "title": current_book.booktitle})
   

    elif "image" in file:
        BASE_DIR = Path(__file__).resolve().parent.parent
        MEDIA_ROOT = os.path.join(BASE_DIR, "media")
        try:
            first, second, image = file.partition("images")
            imageurl = f"{MEDIA_ROOT}/images{image}"
            return FileResponse(open(imageurl, "rb"))
        # Catching errors and serving an error image, but not stopping the whole view because an image is missing
        except Exception as e:
            print(f"An error occurred while loading image {imageurl}:{e}")
            error_url = f"{BASE_DIR}/reader/static/reader/error.png"
            return FileResponse(open(error_url, "rb"))

    elif "ebooks/reader/static/reader/No_Cover.jpg" in file:
        BASE_DIR = Path(__file__).resolve().parent.parent
        no_cover_url = f"{BASE_DIR}/reader/static/reader/No_Cover.jpg"
        return FileResponse(open(no_cover_url, "rb"))

    else:
        try:
            ebookid, second, chapter = file.partition("/")
            current_book = Book.objects.get(pk=ebookid)
            file_path = current_book.file.path
            book = epub.read_epub(file_path)
        

            styles = book.get_items_of_type(ebooklib.ITEM_STYLE)
            style = ""
            for sty in styles:
                try:
                    css = sty.get_content()
                    stylex = css.decode("utf-8")
                    style = f"{style}{stylex}"
                # continuing the view although some css is missing
                except Exception:
                    print(f"An error occurred while processing the style/css of the book:{e}")
                    continue
                
            if "#" in chapter:
                chapter, rest = chapter.split("#")
            if "/" in chapter:
                chapter = chapter.lstrip("/")

            chap = book.get_item_with_href(chapter)
            text = chap.get_body_content().decode("utf-8")

            # changing img sources
            tree = lxml.html.fromstring(text)
            new_images = tree.xpath("//img[@src]")
            for image in new_images:
                try:
                    src = image.get("src")
                    src = src.removeprefix("../")
                    new_src = f"images/{ebookid}/{src}"
                    image.set("src", new_src)
                except Exception as e:
                    print(f"An error occurred while changing img src attributes:{e}")
                    continue
            text = etree.tostring(tree, pretty_print=True, method="html").decode("utf-8")
            return render(request, "display.html", {"content": [text], "style": style, "chapter": file, "ebookid": ebookid })

        except Exception as e:
            return render(request, "errorpage.html", {"text": "The requested content could not be loaded.", "error": e })


def save_note(request):
    if request.method == "POST":
        data = json.loads(request.body)
     
        try:
            book = Book.objects.get(id=data["bookid"])
        except Book.DoesNotExist:
            return JsonResponse({"error": "Book not found."}, status=404)

        text = data["text"]
        if text.strip():
            new_note = Note()
            new_note.text = text
            new_note.book = book
            new_note.save()

            #Processing tags
            try:
                newtags = data["tags"]
                tags = newtags.split(" ")
               

                #dict comprehension!!!
                existing_tags = {tag.name for tag in Tag.objects.all()}
                
                for tag in tags:
                   
                    if tag.strip():
                        # If not just white space!
                        tag = tag.strip().lower()
                        if tag in existing_tags:
                            set_tag = Tag.objects.get(name=tag)
                        else:
                            set_tag = Tag(name=tag)
                            set_tag.save()
                        new_note.tags.add(set_tag)
            except Exception as e:
                return JsonResponse({"message": f"{e}" })
            #Saving Note at the end
            new_note.save()
        return JsonResponse({"message": f"Note saved for: {book}", "Tags": f"{newtags}", "POST": "success"}, status=201)
    else:
        return JsonResponse({"error": "POST request required."}, status=400)


def notes(request, book=None, tag=None):
    books = Book.objects.all()
    # Getting all notes
    notes_query = Note.objects.all().order_by("-timestamp")
    text = "All Notes"
    if request.method == "POST":

            start_date_string = request.POST.get("start-date")
            end_date_string = request.POST.get("end-date")
            book_id = request.POST.get("book")
            tags_string = request.POST.get("tags")

        # Setting up filters
            filter_conditions = Q()
            
            if start_date_string:
                start_year, start_month, start_day = start_date_string.split("-")
                start_date = date(int(start_year), int(start_month), int(start_day))
                filter_conditions &= Q(timestamp__date__gte=start_date)

            if end_date_string:
                end_year, end_month, end_day = end_date_string.split("-")
                end_date = date(int(end_year), int(end_month), int(end_day))
                filter_conditions &= Q(timestamp__date__lte=end_date)

            if book_id:
                filter_conditions &= Q(book=book_id)

            if tags_string:
                tagslist = tags_string.split()
                tags = Tag.objects.filter(name__in=tagslist)
                filter_conditions &= Q(tags__in=tags)
            
            notes_query = notes_query.filter(filter_conditions).distinct()

            text = "Selected Notes"

         
    # assigning notes_query to notes, which is either all Notes or the selected ones if POST request
    notes = notes_query

    if book:
        sel_book = Book.objects.get(pk=book)
        notes = Note.objects.filter(book=sel_book)
    if tag:
        sel_tag = Tag.objects.get(name=tag)
        notes = sel_tag.note_set.all()
    
    return render(request, "notes.html", {"notes": notes, "books": books, "text": text })


def images(request):
    books = Book.objects.all()
    return render(request, "imagelist.html", { "books": books  })

def imageview(request, book):
    current_book = Book.objects.get(id=book)
    if Image.objects.filter(book=current_book):
        images = Image.objects.filter(book=current_book)
        image_urls = []
        image_paths = []
        BASE_DIR = Path(__file__).resolve().parent.parent
        MEDIA_ROOT = os.path.join(BASE_DIR, "media")
        for image in images:
            url = str(image.file)
            img_url = f"/display/{url}"
            image_urls.append(img_url)
            img_path = f"{MEDIA_ROOT}/{url}"
            image_paths.append(img_path)
            zipped_data = zip(image_urls, image_paths)
        return render(request, "images.html", {"zipped_data": zipped_data })
    return render(request, "images.html")