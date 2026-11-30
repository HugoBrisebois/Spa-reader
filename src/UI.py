from datetime import datetime
import logging
from tkinter import *
from tkinter import ttk, filedialog
import tkinter.font as tkfont
from PIL import Image, ImageTk
from books import bookData
from kindle import kindle
from sqlite import db_helper

logger = logging.getLogger(__name__)

COLORS = {
    "bg": "#121316",
    "card": "#1C1E24",
    "border": "#2B2E38",
    "text": "#F4F1EA",
    "muted": "#8E93A4",
    "accent": "#D9822B",
    "accent_hover": "#E8963E",
}


class GUI:
    _cover_image: object | None = None
    _cover_label: ttk.Label | None = None
    _last_rendered_title: str = ""
    _current_cover_size: tuple[int, int] = (140, 210)
    _quote_offset: int = 0
    _total_quotes: int = 0

    @staticmethod
    def setup_styles(root: Tk) -> dict[str, tkfont.Font]:
        root.configure(bg=COLORS["bg"])

        style = ttk.Style(root)
        style.theme_use("clam")

        font = {
            "title": tkfont.Font(family="Sans", size=12, weight="bold"),
            "subtitle": tkfont.Font(family="Sans", size=8),
            "clock": tkfont.Font(family="Sans", size=12, weight="bold"),
            "quote": tkfont.Font(family="Serif", size=9, slant="italic"),
            "ui": tkfont.Font(family="Sans", size=8, weight="bold"),
            "status": tkfont.Font(family="Sans", size=7),
        }

        style.configure("Main.TFrame", background=COLORS["bg"])
        style.configure("Card.TFrame", background=COLORS["card"], borderwidth=1, relief="solid")

        style.configure("Title.TLabel", background=COLORS["bg"], foreground=COLORS["text"], font=font["title"])
        style.configure("Subtitle.TLabel", background=COLORS["bg"], foreground=COLORS["muted"], font=font["subtitle"])
        style.configure("Clock.TLabel", background=COLORS["bg"], foreground=COLORS["accent"], font=font["clock"])
        style.configure("Status.TLabel", background=COLORS["bg"], foreground=COLORS["muted"], font=font["status"])

        style.configure(
            "CoverPlaceHolder.TLabel",
            background=COLORS["card"],
            foreground=COLORS["muted"],
            font=font["ui"],
            anchor="center",
            justify="center",
        )
        style.configure("CoverImage.TLabel", background=COLORS["card"])

        style.configure(
            "Accent.TButton",
            background=COLORS["accent"],
            foreground="#121316",
            font=font["ui"],
            borderwidth=0,
            focusthickness=0,
            padding=(14, 8),
        )
        style.map(
            "Accent.TButton",
            background=[("active", COLORS["accent_hover"]), ("pressed", COLORS["accent"])],
        )

        style.configure(
            "Nav.TButton",
            background=COLORS["card"],
            foreground=COLORS["text"],
            font=font["ui"],
            borderwidth=1,
            focusthickness=0,
            padding=(10, 8),
        )
        style.map("Nav.TButton", background=[("active", COLORS["border"])])

        style.configure(
            "Amber.Horizontal.TProgressbar",
            troughcolor=COLORS["card"],
            background=COLORS["accent"],
            borderwidth=0,
            thickness=4,
        )
        return font

    @staticmethod
    def load_cover(coverFrame: ttk.Frame, clean_title: str):
        w, h = GUI._current_cover_size
        cover_image = bookData.get_cover_for_title(clean_title, width=w, height=h)

        if cover_image:
            cover_label = ttk.Label(coverFrame, image=cover_image, style="CoverImage.TLabel")
        else:
            cover_label = ttk.Label(coverFrame, text="NO COVER\nAVAILABLE", style="CoverPlaceHolder.TLabel")

        if GUI._cover_label is not None:
            GUI._cover_label.destroy()

        GUI._cover_image = cover_image
        GUI._cover_label = cover_label
        cover_label.pack(expand=True, fill=BOTH, padx=6, pady=6)

    @staticmethod
    def refresh_display(db_path: str, widgets: dict):
        data = db_helper.fetch_highlight_view(db_path, offset=GUI._quote_offset)
        GUI._quote_offset = data["offset"]
        GUI._total_quotes = data["total"]

        clean_title = bookData.clean_book_title(data["title"])
        widgets["title"].config(text=clean_title)

        author_str = data["author"] if data["author"] else ""
        prog_str = f" • {data['progress']:.0f}% read" if data["progress"] > 0 else ""
        widgets["subtitle"].config(text=f"{author_str}{prog_str}".strip(" •"))
        widgets["progress"]["value"] = data["progress"]

        quotetext = widgets["quote"]
        quotetext.config(state="normal")
        quotetext.delete("1.0", END)
        quotetext.insert("1.0", data["quote"])
        quotetext.config(state="disabled")
        quotetext.bind("<ButtonPress-1>", lambda e: quotetext.scan_mark(e.x, e.y))
        quotetext.bind("<B1-Motion>", lambda e: quotetext.scan_dragto(e.x, e.y, gain=1))

        counter = f"{data['offset'] + 1}/{data['total']}" if data["total"] > 0 else "0/0"
        sync_short = data["last_sync"].replace("T", " ").replace("Z", " UTC") if data["last_sync"] != "Never" else "Never"
        widgets["status"].config(text=f"Highlight {counter}  •  Synced: {sync_short}")

        if clean_title != GUI._last_rendered_title:
            GUI._last_rendered_title = clean_title
            GUI.load_cover(widgets["cover_frame"], clean_title)

    @staticmethod
    def step_highlight(db_path: str, widgets: dict, delta: int):
        if GUI._total_quotes <= 0:
            return
        GUI._quote_offset = (GUI._quote_offset + delta) % GUI._total_quotes
        GUI.refresh_display(db_path, widgets)

    @staticmethod
    def open_fileDialog(db_path: str, widgets: dict):
        file_path = filedialog.askopenfilename(
            title="Select Kindle Clippings or KoboReader.sqlite",
            filetypes=[("Reader Files", "*.txt *.sqlite"), ("All files", "*.*")]
        )
        if not file_path:
            return

        """
        if file_path.lower().endswith(".sqlite"):
            added = kobo.ingest_kobo_db(db_path, file_path)
            logger.info("Imported %d new Kobo highlights", added)
        else:
            clippings = kindle.parse_kindle_clippings(file_path)
            added = db_helper.import_kindle_batch(db_path, clippings)
            logger.info("Imported %d new Kindle highlights", added)
        """

        clippings = kindle.parse_kindle_clippings(file_path)
        added = db_helper.import_kindle_batch(db_path, clippings)
        logger.info("imported %d new Kindle highlights", added)

        GUI._quote_offset = 0  # Jump to newest highlight after import
        GUI.refresh_display(db_path, widgets)

    @staticmethod
    def update_time(timeLabel):
        timeLabel.config(text=datetime.now().strftime("%H:%M"))
        timeLabel.after(1000, lambda: GUI.update_time(timeLabel))

    @staticmethod
    def poll_database(db_path: str, root, widgets: dict):
        GUI.refresh_display(db_path, widgets)
        root.after(3000, lambda: GUI.poll_database(db_path, root, widgets))

    @staticmethod
    def UI(db_path: str, fullscreen: bool = False):
        root = Tk()
        root.title("Spa-Reader")
        root.geometry("800x480")

        font = GUI.setup_styles(root)

        # Fullscreen & highlight navigation keyboard shortcuts
        root.attributes("-fullscreen", fullscreen)
        root.bind("<F11>", lambda e: root.attributes("-fullscreen", not root.attributes("-fullscreen")))
        root.bind("<Escape>", lambda e: root.attributes("-fullscreen", False))

        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        mainFrame = ttk.Frame(root, padding=16, style="Main.TFrame")
        mainFrame.grid(column=0, row=0, sticky=(N, W, E, S))
        mainFrame.columnconfigure(1, weight=1)
        mainFrame.rowconfigure(2, weight=1)

        # Left column: Cover card
        coverFrame = ttk.Frame(mainFrame, style="Card.TFrame", width=152, height=222)
        coverFrame.grid(column=0, row=0, rowspan=4, padx=(0, 24), sticky=(N, S, W))
        coverFrame.pack_propagate(False)

        # Header row: Title + Clock
        bookTitleLabel = ttk.Label(
            mainFrame, 
            text="Loading...",
            style="Title.TLabel",
            wraplength=480,
            justify=LEFT,
        )
        bookTitleLabel.grid(column=1, row=0, sticky=(W, N))

        timeLabel = ttk.Label(mainFrame, text=datetime.now().strftime("%H:%M"), style="Clock.TLabel")
        timeLabel.grid(column=2, row=0, sticky=(E, N), padx=(12, 0))

        # Subtitle + Progress bar row
        metaFrame = ttk.Frame(mainFrame, style="Main.TFrame")
        metaFrame.grid(column=1, row=1, columnspan=2, sticky=(W, E), pady=(2, 6))
        metaFrame.columnconfigure(0, weight=1)

        subtitleLabel = ttk.Label(metaFrame, text="", style="Subtitle.TLabel")
        subtitleLabel.grid(column=0, row=0, sticky=W)

        progressBar = ttk.Progressbar(
            metaFrame, style="Amber.Horizontal.TProgressbar", mode="determinate", maximum=100
        )
        progressBar.grid(column=0, row=1, sticky=(W, E), pady=(4, 0))

        # Middle row: Scrollable Quote Card
        quoteCard = ttk.Frame(mainFrame, padding=16, style="Card.TFrame")
        quoteCard.grid(column=1, row=2, columnspan=2, pady=8, sticky=(N, W, E, S))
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
        quotetext.grid(column=0, row=0, sticky=(N, W, E, S))

        # Bottom row: Controls (left) + Sync Status Footer (right)
        bottomFrame = ttk.Frame(mainFrame, style="Main.TFrame")
        bottomFrame.grid(column=1, row=3, columnspan=2, sticky=(W, E, S), pady=(6, 0))
        bottomFrame.columnconfigure(1, weight=1)

        controlsFrame = ttk.Frame(mainFrame, style="Main.TFrame")
        controlsFrame.grid(column=1, row=3, sticky=(W, S), pady=(6, 0))

        statusLabel = ttk.Label(mainFrame, text="", style="Status.TLabel")
        statusLabel.grid(column=2, row=3, sticky=(E, S), pady=(6, 4))

        widgets = {
            "cover_frame": coverFrame,
            "title": bookTitleLabel,
            "subtitle": subtitleLabel,
            "progress": progressBar,
            "quote": quotetext,
            "status": statusLabel,
        }

        prev_btn = ttk.Button(
            controlsFrame, text="<", style="Nav.TButton", cursor="hand2",
            command=lambda: GUI.step_highlight(db_path, widgets, +1),
        )
        prev_btn.pack(side=LEFT, padx=(0, 6))

        next_btn = ttk.Button(
            controlsFrame, text=">", style="Nav.TButton", cursor="hand2",
            command=lambda: GUI.step_highlight(db_path, widgets, -1),
        )
        next_btn.pack(side=LEFT, padx=(0, 12))

        file_btn = ttk.Button(
            controlsFrame, text="Import Kindle / Kobo", style="Accent.TButton", cursor="hand2",
            command=lambda: GUI.open_fileDialog(db_path, widgets),
        )
        file_btn.pack(side=LEFT)

        root.bind("<Left>", lambda e: GUI.step_highlight(db_path, widgets, +1))
        root.bind("<Right>", lambda e: GUI.step_highlight(db_path, widgets, -1))

        # Proportional multi-font & cover scaling on window resize
        def on_resize(event):
            if event.widget is root:
                scale = event.width / 800.0

                font["title"].configure(size=max(10, min(18, int(12 * scale))))
                font["subtitle"].configure(size=max(8, min(12, int(8 * scale))))
                font["clock"].configure(size=max(10, min(18, int(12 * scale))))
                font["quote"].configure(size=max(8, min(12, int(9 * scale))))
                font["ui"].configure(size=max(8, min(12, int(9 * scale))))
                font["status"].configure(size=max(7, min(10, int(8 * scale))))

                new_w = max(110, min(240, int(event.width * 0.16)))
                new_h = int(new_w * 1.5)
                coverFrame.config(width=new_w + 10, height=new_h + 10)

                available_title_w = event.width - (new_w + 140)
                bookTitleLabel.config(wraplength=max(180, available_title_w))

                if (
                    bookData.last_raw_image is not None
                    and GUI._cover_label is not None
                    and abs(new_w - GUI._current_cover_size[0]) >= 4
                ):
                    GUI._current_cover_size = (new_w, new_h)
                    resized = bookData.last_raw_image.resize((new_w, new_h), Image.Resampling.LANCZOS)
                    GUI._cover_image = ImageTk.PhotoImage(resized)
                    GUI._cover_label.config(image=GUI._cover_image)

        root.bind("<Configure>", on_resize)

        GUI.refresh_display(db_path, widgets)
        GUI.update_time(timeLabel)
        GUI.poll_database(db_path, root, widgets)

        root.mainloop()