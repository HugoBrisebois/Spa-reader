from datetime import datetime
from tkinter import *
from tkinter import ttk, filedialog
import tkinter.font as tkfont
from books import bookData
from kindle import kindle
from sqlite import db_helper
from PIL import Image, ImageTk

COLORS = {
    "bg": "#121316",
    "card": "#1C1E24",
    "border": "#2B2E38",
    "text": "#F4F1EA",
    "muted": "#8E93A4",
    "accent": "#D9822B",
    "accent_hover": "#e8963E",
}


class GUI:
    _cover_image: object | None = None
    _cover_label: ttk.Label | None = None
    _last_rendered_title: str = ""

    @staticmethod
    def setup_styles(root: Tk) -> dict[str, tkfont.Font]:

        fonts = tkfont

        root.configure(bg=COLORS["bg"])

        style = ttk.Style(root)
        style.theme_use("clam")

        # name font for clean typography hierarchy
        font = {
            "title": fonts.Font(family="Sans", size=18, weight="bold"),
            "clock": fonts.Font(family="Sans", size=16, weight="bold"),
            "quote": fonts.Font(family="Serif", size=13, slant="italic"),
            "ui": fonts.Font(family="Sans", size=10, weight="bold"),
        }

        # frame styles
        style.configure("Main.TFrame", background=COLORS["bg"])
        style.configure(
            "Card.TFrame",
            background=COLORS["card"],
            borderwidth=1,
            relief="solid",
        )

        # label styles
        style.configure(
            "Title.TLabel",
            background=COLORS["bg"],
            foreground=COLORS["text"],
            font=font["title"],
        )

        style.configure(
            "Clock.TLabel",
            background=COLORS["bg"],
            foreground=COLORS["accent"],
            font=font["clock"],
        )

        style.configure(
            "Quote.TLabel",
            background=COLORS["card"],
            foreground=COLORS["text"],
            font=font["quote"],
        )

        style.configure(
            "CoverPlaceHolder.TLabel",
            background=COLORS["card"],
            foreground=COLORS["muted"],
            font=font["ui"],
            anchor="center",
            justify="center",
        )
        style.configure(
            "CoverImage.TLabel",
            background=COLORS["card"],
        )

        # make a flat modern button style
        style.configure(
            "Accent.TButton",
            background=COLORS["accent"],
            foreground="#121316",
            font=font["ui"],
            borderwidth=0,
            focusthickness=0,
            padding=(16,10),
        )
        style.map(
            "Accent.TButton",
            background=[("active", COLORS["accent_hover"]), ("pressed", COLORS["accent"])],
        )
        return font


    @staticmethod
    def load_cover(coverFrame: ttk.Frame, clean_title: str):
        cover_url = bookData.getBookOLID(clean_title)
        cover_image = (
            bookData.fetch_cover_image(cover_url, width=140, height=210)
            if cover_url
            else None
        )

        if cover_image:
            cover_label = ttk.Label(coverFrame, image=cover_image, style="CoverImage.TLabel")
        else:
            cover_label = ttk.Label(coverFrame, text="[No Available Cover]", style="CoverPlaceHolder.TLabel")

        if GUI._cover_label is not None:
            GUI._cover_label.destroy()

        GUI._cover_image = cover_image
        GUI._cover_label = cover_label
        cover_label.pack(expand=True, fill=BOTH, padx=6, pady=6)

    @staticmethod
    def refresh_display(db_path: str, mainFrame, bookTitleLabel, quotetext):
        raw_title, quote = db_helper.fetch_active_book_and_quote(db_path)
        clean_title = bookData.clean_book_title(raw_title)

        bookTitleLabel.config(text=clean_title)
        quotetext.config(state="normal")
        quotetext.delete("1.0", END)
        quotetext.insert("1.0", quote)
        quotetext.config(state="disabled")


        if clean_title != GUI._last_rendered_title:
            GUI._last_rendered_title = clean_title
            GUI.load_cover(mainFrame, clean_title)


    @staticmethod
    def open_fileDialog(db_path: str, mainFrame, bookTitleLabel, quoteLabel):
        file_path = filedialog.askopenfilename(
            title="Select Kindle Clippings or KoboReader.sqlite",
            filetypes=[("Reader Files", "*.txt *.sqlite"), ("All files", "*.*")]
        )
        if not file_path:
            return

        clippings = kindle.parse_kindle_clippings(file_path)
        db_helper.import_kindle_batch(db_path, clippings)

        GUI.refresh_display(db_path, mainFrame, bookTitleLabel, quoteLabel)

    @staticmethod
    def update_time(timeLabel):
        timeLabel.config(text=datetime.now().strftime("%H:%M"))
        timeLabel.after(1000, lambda: GUI.update_time(timeLabel))

    @staticmethod
    def poll_database(db_path: str, root, mainFrame, bookTitleLabel, quoteLabel):
        GUI.refresh_display(db_path, mainFrame, bookTitleLabel, quoteLabel)
        root.after(3000, lambda: GUI.poll_database(db_path, root, mainFrame, bookTitleLabel, quoteLabel))

    @staticmethod
    def UI(db_path: str, fullscreen: bool = False):
        root = Tk()
        root.title("Spa-Reader")
        root.geometry("800x480")

        # import styling
        font = GUI.setup_styles(root)

        # Fullscreen toggle (F11 to toggle, Escape to exit)
        root.attributes("-fullscreen", fullscreen)
        root.bind("<F11>", lambda e: root.attributes("-fullscreen", not root.attributes("-fullscreen")))
        root.bind("<Escape>", lambda e: root.attributes("-fullscreen", False))

        # Responsive grid weights for auto-scaling
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        mainFrame = ttk.Frame(root, padding=24, style="Main.TFrame")
        mainFrame.grid(column=0, row=0, sticky=(N, W, E, S))
        mainFrame.columnconfigure(1, weight=1)
        mainFrame.rowconfigure(1, weight=1)

        # left column style cover card
        coverFrame = ttk.Frame(mainFrame, style="Card.TFrame", width=164, height=240)
        coverFrame.grid(column=0, row=0, rowspan=3, padx=(0, 24), sticky=(N, S, W))
        coverFrame.grid_propagate(False)

        # header row book title(on the left) and the amber clock (on the right)
        bookTitleLabel = ttk.Label(mainFrame, text="loading", style="Title.TLabel")
        bookTitleLabel.grid(column=1, row=0, sticky=(W, N), pady=(0, 8))

        timeLabel = ttk.Label(mainFrame, text=datetime.now().strftime("%H:%M"), style="Clock.TLabel")
        timeLabel.grid(column=2, row=0, sticky=(E, N), padx=(16, 0))

        # middle row elevated quote card
        quoteCard = ttk.Frame(mainFrame, padding=18, style="Card.TFrame")
        quoteCard.grid(column=1, row=1, columnspan=2, pady=12, sticky=(N, W, E, S))
        quoteCard.columnconfigure(0, weight=1)
        quoteCard.rowconfigure(0, weight=1)

        quotetext = Text(
            quoteCard,
            wrap="word",
            bg=COLORS["card"],
            fg=COLORS["text"],
            font=font["quote"],
            bd=0,
            highlightthickness=0,
            relief="flat",
            state="disabled",
            cursor="arrow",
        )
        quotetext.grid(column=0, row=0, sticky=(N,W,E,S))

        # bottom row (styled import button)
        file_btn = ttk.Button(
            mainFrame,
            text="Import My Clippings",
            style="Accent.TButton",
            cursor="hand2",
            command=lambda: GUI.open_fileDialog(db_path, coverFrame, bookTitleLabel, quotetext),
        )
        file_btn.grid(column=1, row=2, sticky=(W,S), pady=(8, 0))

        # proportional multi-font scaling on window resize
        last_cover_w = [140]

        def on_resize(event):
            if event.widget is root:
                scale = event.width / 800.0

                # Keep title & clock big, keep quote text smaller and capped at 14pt
                font["title"].configure(size=max(12, min(26, int(18 * scale))))
                font["clock"].configure(size=max(12, min(24, int(16 * scale))))
                font["quote"].configure(size=max(9, min(14, int(10 * scale))))
                font["ui"].configure(size=max(9, min(15, int(10 * scale))))

                # Resize the cover card and image proportionally (2:3 book ratio)
                new_w = max(120, min(280, int(event.width * 0.18)))
                new_h = int(new_w * 1.5)
                coverFrame.config(width=new_w + 12, height=new_h + 12)

                if (
                    bookData.last_raw_image is not None
                    and  GUI._cover_label is not None
                    and abs(new_w - last_cover_w[0]) >= 4
                ):
                    last_cover_w[0] = new_w
                    resized = bookData.last_raw_image.resize((new_w, new_h), Image.Resampling.LANCZOS)
                    GUI._cover_image = ImageTk.PhotoImage(resized)
                    GUI._cover_label.config(image=GUI._cover_image)


        root.bind("<Configure>", on_resize)

        GUI.refresh_display(db_path, coverFrame, bookTitleLabel, quotetext)
        GUI.update_time(timeLabel)
        GUI.poll_database(db_path, root, coverFrame, bookTitleLabel, quotetext)

        root.mainloop()