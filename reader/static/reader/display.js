document.addEventListener("DOMContentLoaded", () => {

        Restore_Style();
        const menu_button = document.getElementById("menu_button");
        menu_button.addEventListener("click", () => Open_Controlbox(menu_button));

        document.getElementById("increase-fontsize").addEventListener("click", () => Increase_Fontsize());
    

        document.getElementById("decrease-fontsize").addEventListener("click", () => Decrease_Fontsize());
    
        document.getElementById("dark-mode").addEventListener("click", () => Darkmode());

        document.getElementById("light-mode").addEventListener("click", () => Lightmode());

        document.getElementById("sepia-mode").addEventListener("click", () => Sepiamode());

        document.getElementById("bluelight-mode").addEventListener("click", () => Bluelightfiltermode());

        const reading_button = document.getElementById("reading_button");
        reading_button.addEventListener("click", () => Readingmode(reading_button));

        const notepad_button = document.getElementById("open-notepad");
        notepad_button.addEventListener("click", () => Open_Notepad(notepad_button));
    
        
        document.getElementById("save_note").addEventListener("click", () => Save_Note());

})

function Restore_Style() {
    const mode = localStorage.getItem("Mode");
    /*const width = localStorage.getItem("Width");*/
    if (mode === "Dark") { Darkmode()}
    else if (mode === "Light") { Lightmode()}
    else if (mode === "Sepia") { Sepiamode()}
    else if (mode === "Bluelight") { Bluelightfiltermode() };

    /*if (width) { Readingmode() }*/
}


function Open_Controlbox(menu_button) {
    const controlbox = document.getElementById("controlbox");
    const display = window.getComputedStyle(controlbox).display;

    if (display === "none") {
        controlbox.style.display = "block";
        menu_button.textContent = "Close Menu"
        
    }
    else if (display === "block") {
        controlbox.style.display = "none";
        menu_button.textContent = "Open Menu"
    }

}

function Increase_Fontsize() {
    const body = document.getElementById("book_wrap_div");
    const fontsize = parseFloat(body.style.fontSize);
    const new_fontsize = Math.min(400, fontsize + 10)
    body.style.fontSize = new_fontsize + "%";
    console.log("Increase_Fontsize executed");
    console.log(new_fontsize);
    localStorage.setItem("fontsize", new_fontsize)

    
}

function Decrease_Fontsize() {
    const body = document.getElementById("book_wrap_div");
    const fontsize = parseFloat(body.style.fontSize);
    const new_fontsize = Math.max(20, fontsize - 10);
    body.style.fontSize = new_fontsize + "%";
    console.log("Decrease_Fontsize executed");
    console.log(new_fontsize);
    localStorage.setItem("fontsize", new_fontsize)

    
}

function Darkmode() {
    const body = document.querySelector("body");
    const classes = body.classList;
    classes.remove("lightmode", "sepiamode", "bluelightmode");
    classes.toggle("darkmode");
    const page = document.documentElement;
    const pageclasses = page.classList;
    pageclasses.remove("lightmode", "sepiamode", "bluelightmode");
    const result = pageclasses.toggle("darkmode");
    if (result) {
        localStorage.setItem("Mode", "Dark");
    }
    else {
        localStorage.removeItem("Mode")
    }

}
function Lightmode() {
    const body = document.querySelector("body");
    const classes = body.classList;
    classes.remove("darkmode", "sepiamode", "bluelightmode");
    classes.toggle("lightmode");
    const page = document.documentElement;
    const pageclasses = page.classList;
    pageclasses.remove("darkmode", "sepiamode", "bluelightmode");
    const result = pageclasses.toggle("lightmode");
    if (result) {
        localStorage.setItem("Mode", "Light");
    }
    else {
        localStorage.removeItem("Mode")
    }
}
function Sepiamode() {
    const body = document.querySelector("body");
    const classes = body.classList;
    classes.remove("darkmode", "lightmode", "bluelightmode");
    classes.toggle("sepiamode");
    const page = document.documentElement;
    const pageclasses = page.classList;
    pageclasses.remove("darkmode", "lightmode", "bluelightmode");
    const result = pageclasses.toggle("sepiamode");
    if (result) {
        localStorage.setItem("Mode", "Sepia");
    }
    else {
        localStorage.removeItem("Mode")
    }
}
function Bluelightfiltermode() {
    const body = document.querySelector("body");
    const classes = body.classList;
    classes.remove("lightmode", "sepiamode", "darkmode");
    classes.toggle("bluelightmode");
    const page = document.documentElement;
    const pageclasses = page.classList;
    pageclasses.remove("lightmode", "sepiamode", "darkmode");
    const result = pageclasses.toggle("bluelightmode");
    if (result) {
        localStorage.setItem("Mode", "Bluelight");
    }
    else {
        localStorage.removeItem("Mode")
    }
}

function Readingmode(reading_button) {
    const body = document.querySelector("body");
    const classes = body.classList;
    const result = classes.toggle("reading_mode");
    if (result) {
        reading_button.innerHTML = "Full Width<br>Mode";
        /*localStorage.setItem("Width", "Yes")*/
    }
    else {
        reading_button.innerHTML = "Reading<br>Mode";
        /*localStorage.removeItem("Width")*/
    }
    }


function Open_Notepad(notepad_button) {
    const notepad = document.getElementById("notepad_div");
    const display = window.getComputedStyle(notepad).display;
    if (display === "none") {
        notepad.style.display = "block";
        notepad_button.innerHTML = "Close<br>Notpad"
    }
    else {
        notepad.style.display = "none";
        notepad_button.innerHTML = "Open<br>Notepad"
    }

}


async function Save_Note() {
    const note_text = document.getElementById("note-text").value;
    const note_tags = document.getElementById("note-tags").value;
    const curr_url = window.location.href;
    const csrftoken = Cookies.get('csrftoken');
    const book = document.getElementById("notepad_div").dataset.book;

    try {
        const response = await fetch("/savenote", {
            method: "POST",
            headers: {'X-CSRFToken': csrftoken},
            mode: 'same-origin',
            body: JSON.stringify({
            text: note_text,
            tags: note_tags,
            url: curr_url,
            bookid: book }), });

        const result = await response.json();
        console.log(result);
        document.getElementById("note-text").value = "";
        document.getElementById("note-tags").value = "";
        document.getElementById("notepad_div").style.display = "none";
        document.getElementById("controlbox").style.display = "none";
        document.getElementById("open-notepad").innerHTML = "Open<br>Notepad";
    
        }  

    catch (err) {
        console.error("Error during Saving Note", err)} }


