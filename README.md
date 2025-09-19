# epubreader

Epubreader is a browser-based ebook reader for EPUB files built with Django. It offers a customizable reading experience and local access to your ebook collection across different devices.
**Important:** This app was not designed for running it in a publicly available manner. In this scenario there are multiple security risks. Only give people access to it that you know and trust and apply rigorous access control to your server, if you're deploying it over the internet to use it remotely.

---

## Features

- Upload and read `.epub` books in your browser
- Customizable reading interface (color themes, fontsize, layout)
- Inline note-taking with tags and filters
- Mobile-responsive design
- Image extraction and viewing per book

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/yourusername/epubreader.git
   cd epubreader
   ```

2. Create a virtual environment and install the required dependencies:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. Run the server:

   ```bash
   python manage.py runserver
   ```
   The database is already filled with example content. If you want to start with an empty database, run "python manage.py flush" (see Usage for more info on that)
---

## Usage

Visit `http://127.0.0.1:8000` to view your booklist. If you click on **"Upload Book"** in the navigation bar, you can upload your own EPUB books.

* Only `.epub` files are supported. Use a tool like *Calibre* to convert other formats. The User Manual for it comes with the package, see "Calibre User Manual" in your booklist.
* You’ll need to provide a title. Author and category are optional.
* Long book titles may negatively affect the layout on mobile devices.

If the upload is successful, you’ll be redirected to the **"Booklist"** page. There, each book is listed with:

* Its title
* Book ID
* Author and category (if provided)
* Cover image (if extractable from the EPUB file, otherwise, a default image is shown)

As you see, there are six books (published under public license) pre-loaded in your booklist for demonstration purposes.
Clicking on a book’s title opens the reader page. The book’s CSS is applied directly, and content is displayed in a continuous scroll (not paginated). On the bottom-right, click **"Open Menu"** and a modal with 6 buttons pops up. With these you can customise the appearance of the page:

* Increase or decrease font size in small increments. Only the size of the book text is changed, so the layout of the other elements is not affected. These changes will be preserved when you switch to the reader page of another book.
* Change the color theme: Available themes are Dark Mode, Sepia Mode, Bluelight (Filter) Mode and Light Mode, which can be the same or similar to viewing the book without choosing a theme for most books. To go back to the default, just click the same button again. The color themes are preserved too when switching between books.
* Enable *Reading Mode* which adds large side margins for better focus on the text. To switch back to the default, toggle back to Full Width Mode.


When you click **"Open Notepad"** (second button from the top on the left) in the modal, a Notepad element appears on the bottom-left of the screen. In the first field you can add one or more tags separated by whitespace to identify and group your notes. In the big field below you can add text of up to 1000 characters. It is intended to enable pasting excerpts from the book to facilitate private research. Once you click *Save Note* the note will be saved in the database, including timestamp and reference to the book which was viewed, and the element is closed. If you want to discard your note, click *Close Notpad* (the same button that opened it).

On the top right corner there is a link saying *Back to book list* while you are viewing the whole book, and *Go back to full book" if you are viewing a chapter. Another way of switching between books is just appending the Book ID of the respective book in the url after "display/".

To view and filter notes, click the **"Notes"** header:

* Default view: all notes (two are already in there for demonstration purposes)
* Filter by time period, book, or tag
* Click a tag or book title to see related notes
* Or visit `/notes/<Book ID>` directly

In the **"Images"** section, select any book to view all its images. These are extracted and saved during upload, and their file paths are shown alongside.

To manage the content in your application, click on **"Edit"** in the navigation bar. In this administration interface you can delete books, notes or images from the database, so they won't get displayed in the app anymore. The EPUB and image files remain in your media directory though, please delete manually if desired. Also you can modify the information of your books and notes, e.g. change the title or author of a book, assign a new category to it or add a tag to a note. To do this, log in with username "editor" and the password "Q2Fn9jZGjz6Azt3h". **IMPORTANT**: Please change the password once you log in for the first time by clicking "Change Password" in the top right corner of the administration page, even though the app is not for public use. To go back to the web app, click on "View Site" left of "Change Password".
If you want to start with a clean slate and reset the ID counter, so e.g. Book IDs will start from 1 again, you can run "python manage.py flush" in your terminal. Be careful, this will delete all the content in the app as well as the editor user for the administration interface. You'll have to create a superuser or a new user with limited privileges to be able to log into the admin interface again, you can find the necessary steps here: https://docs.djangoproject.com/en/5.2/topics/auth/default/

---


## File Structure

* `models.py`: Defines models for books, notes, and tags and images
* `views.py`: Handles file processing and rendering of all pages
* `urls.py`: URL patterns including `re_path` usage for book-specific pages
* `templates/`: 8 HTML templates to be rendered by the respective view in views.py
* `static/`: JavaScript and CSS files, plus a default cover image for books which don't provide one, as well as an error image being used when images can't be loaded. Don't delete.
* `media/`: Stores uploaded EPUB files and extracted images. Already contains 6 public domain EPUB files for demonstration purposes. The extracted images for each book are in directories named after the ID of the respective book in the subdirectory "images", user imported files will be placed after the same pattern


---

## Security & Deployment Notes

This app is not hardened for public internet use.

* No authentication for frontend users
* Sensitive actions accessible without access control (uploads, notes)
* If deploying remotely:
   * Add and implement Django's user authentication module (`django.contrib.auth`)
   * Use HTTPS
   * Protect with VPN or firewall
   * Set `DEBUG = False` in `settings.py` to avoid exposing sensitive error messages
   * Configure static file serving with a web server (e.g., Nginx)
   * Don't forget to change the preconfiguered admin password!


## Known Issues / Limitations

* Ensure your `media/` directory is writable to enable extracting and displaying images from the EPUB files you upload.
* Tested with various EPUB files, but due to inconsistencies in EPUB structure, in rare cases links to chapters inside the book might not work.
* Optimised for Chromium-based browsers (e.g., Chrome, Edge).
* If you try to access an ebook that doesn't exist by appending an invalid Book ID to the URL or the reader can't access the ebook resource that you are requesting, you get presented with an error page containing the Exception. If there's a problem with individual elements of the requested reader page, it will still get rendered and an error message with the Exception is printed to the console.

---

## Contributions

Pull requests and issues are welcome. Please open an issue first if you’d like to suggest a major change.