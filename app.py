import os
import queue
import shutil
import sys
import threading
from datetime import datetime
from tkinter import filedialog, ttk

if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

import customtkinter as ctk
from PIL import Image
from tkinterdnd2 import DND_FILES, TkinterDnD

from paths import path_data

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

HISTORY_DIR = path_data("riwayat")


class UploadPage(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master, fg_color="transparent")
        self.controller = controller
        self.filepath = None

        self.topbar = ctk.CTkFrame(master=self, fg_color="transparent")
        self.topbar.pack(fill="x", padx=20, pady=(15, 0))

        self.btn_about = ctk.CTkButton(
            master=self.topbar,
            text="Tentang",
            width=80,
            height=28,
            fg_color="transparent",
            border_width=1,
            command=lambda: self.controller.show_page("AboutPage"),
        )
        self.btn_about.pack(side="right")

        self.btn_history = ctk.CTkButton(
            master=self.topbar,
            text="Riwayat",
            width=80,
            height=28,
            fg_color="transparent",
            border_width=1,
            command=lambda: self.controller.show_page("HistoryPage"),
        )
        self.btn_history.pack(side="right", padx=(0, 10))

        ctk.CTkLabel(
            master=self, text="Masukkan Citra GeoTIFF", font=("Arial", 18, "bold")
        ).pack(pady=(30, 30))

        self.dnd_box = ctk.CTkFrame(
            master=self,
            width=600,
            height=200,
            border_width=1,
            border_color="#8E8E8E",
            fg_color="#1E1E1E",
        )
        self.dnd_box.pack(pady=30)
        self.dnd_box.pack_propagate(False)

        self.dnd_label = ctk.CTkLabel(
            master=self.dnd_box,
            text="Drop file GeoTIFF (.tiff) di sini!",
            font=("Arial", 12),
            fg_color="transparent",
        )
        self.dnd_label.pack(expand=True)

        self.dnd_box.drop_target_register(DND_FILES)
        self.dnd_box.dnd_bind("<<Drop>>", self.on_drop)

        ctk.CTkLabel(master=self, text="atau", font=("Arial", 12)).pack(pady=(20, 20))

        self.btn_upload = ctk.CTkButton(
            master=self,
            width=100,
            height=30,
            corner_radius=4,
            text="upload file",
            font=("Arial", 12, "bold"),
            command=self.open_file_dialog,
        )
        self.btn_upload.pack()

    def on_drop(self, event):
        path = event.data.strip("{}")
        self.validate_path(path)

    def open_file_dialog(self):
        path = filedialog.askopenfilename(
            title="Pilih Citra GeoTIFF",
            filetypes=[("GeoTIFF Files", "*.tif *.tiff"), ("All Files", "*.*")],
        )
        if path:
            self.validate_path(path)

    def validate_path(self, path):
        if path.lower().endswith((".tif", ".tiff")):
            self.controller.geotiff_path = path
            self.controller.show_page("PreviewPage")
        else:
            self.dnd_box.configure(border_color="#E74C3C")
            self.dnd_label.configure(
                text="Format salah! Harap masukkan file .tif atau .tiff",
                text_color="#E74C3C",
            )


class AboutPage(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master, fg_color="transparent")
        self.controller = controller

        topbar = ctk.CTkFrame(master=self, fg_color="transparent")
        topbar.pack(fill="x", padx=20, pady=(15, 0))

        ctk.CTkButton(
            master=topbar,
            text="← Kembali",
            width=90,
            height=28,
            fg_color="transparent",
            border_width=1,
            command=lambda: self.controller.show_page("UploadPage"),
        ).pack(side="left")

        ctk.CTkLabel(
            master=self, text="Tentang Aplikasi", font=("Arial", 18, "bold")
        ).pack(pady=(20, 10))

        self.scroll_frame = ctk.CTkScrollableFrame(
            master=self, fg_color="#1E1E1E", border_width=1, border_color="#8E8E8E"
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))

        self.add_heading("Apa itu Jago Maninjau Extractor?")
        self.add_paragraph(
            "Jago Maninjau Extractor adalah aplikasi desktop untuk mengekstrak data spasial "
            "Keramba Jaring Apung (KJA) secara otomatis dari citra GeoTIFF, menggunakan "
            "instance segmentation (YOLO)."
        )

        self.add_heading("Apa gunanya?")
        self.add_paragraph(
            "Menghitung jumlah rangkaian KJA, menentukan lokasinya, dan mengestimasi luasannya "
            "tanpa digitasi manual satu per satu."
        )

        self.add_heading("Cara pakai")
        self.add_paragraph(
            "1. Di halaman utama, drop atau upload file GeoTIFF (.tif / .tiff).\n"
            "2. Cek preview citra, lalu klik Lanjutkan.\n"
            "3. Tunggu proses inferensi sampai selesai.\n"
            "4. Lihat hasilnya, lalu download peta (PNG) dan data (GeoJSON / CSV) sesuai kebutuhan.\n"
            "5. Semua hasil otomatis tersimpan di menu Riwayat."
        )

        self.add_heading("Keluaran")
        self.add_paragraph(
            "Peta hasil deteksi (PNG), data poligon (GeoJSON), dan tabel atribut (CSV) "
            "berisi ID, lokasi geografis, lokasi piksel, dan estimasi luasan."
        )

        self.add_heading("Teknologi")
        self.add_paragraph(
            "Didukung teknologi inferensi berbasis Computer Vision "
            "dengan model YOLOv11m-Seg, proses deteksi rangkaian KJA "
            "dapat berjalan secara otomatis dan efisien."
        )

    def add_heading(self, text):
        ctk.CTkLabel(
            master=self.scroll_frame, text=text, font=("Arial", 14, "bold"), anchor="w"
        ).pack(fill="x", padx=15, pady=(15, 3))

    def add_paragraph(self, text):
        ctk.CTkLabel(
            master=self.scroll_frame,
            text=text,
            font=("Arial", 12),
            anchor="w",
            justify="left",
            wraplength=520,
        ).pack(fill="x", padx=15, pady=(0, 5))


class HistoryPage(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master, fg_color="transparent")
        self.controller = controller

        topbar = ctk.CTkFrame(master=self, fg_color="transparent")
        topbar.pack(fill="x", padx=20, pady=(15, 0))

        ctk.CTkButton(
            master=topbar,
            text="← Kembali",
            width=90,
            height=28,
            fg_color="transparent",
            border_width=1,
            command=lambda: self.controller.show_page("UploadPage"),
        ).pack(side="left")

        ctk.CTkLabel(
            master=self, text="Riwayat Ekstraksi", font=("Arial", 18, "bold")
        ).pack(pady=(20, 10))

        self.scroll_frame = ctk.CTkScrollableFrame(
            master=self, fg_color="#1E1E1E", border_width=1, border_color="#8E8E8E"
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))

    def load_data(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        if not os.path.isdir(HISTORY_DIR):
            items = []
        else:
            items = sorted(os.listdir(HISTORY_DIR), reverse=True)

        if not items:
            ctk.CTkLabel(
                master=self.scroll_frame, text="Belum ada riwayat ekstraksi."
            ).pack(pady=30)
            return

        for name in items:
            row = ctk.CTkFrame(master=self.scroll_frame, border_width=1)
            row.pack(fill="x", padx=10, pady=5)

            ctk.CTkLabel(
                master=row, text=name, font=("Arial", 12), anchor="w"
            ).pack(side="left", padx=15, pady=12)

            ctk.CTkButton(
                master=row,
                text="Hapus",
                width=60,
                fg_color="#E74C3C",
                hover_color="#C0392B",
                command=lambda n=name: self.delete_item(n),
            ).pack(side="right", padx=(5, 15))

            ctk.CTkButton(
                master=row,
                text="Buka Folder",
                width=90,
                command=lambda n=name: os.startfile(os.path.join(HISTORY_DIR, n)),
            ).pack(side="right", padx=5)

    def delete_item(self, name):
        shutil.rmtree(os.path.join(HISTORY_DIR, name))
        self.load_data()


class PreviewPage(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master, fg_color="transparent")
        self.controller = controller

        ctk.CTkLabel(master=self, text="Preview", font=("Arial", 18, "bold")).pack(
            pady=(50, 30)
        )

        self.file_info_label = ctk.CTkLabel(
            master=self, text="Belum ada file", font=("Arial", 10)
        )
        self.file_info_label.pack()

        self.image_label = ctk.CTkLabel(master=self, text="")
        self.image_label.pack(pady=30)

        self.button_frame = ctk.CTkFrame(master=self, width=320, height=50)
        self.button_frame.pack(pady=10)
        self.button_frame.pack_propagate(False)

        self.btn_continue = ctk.CTkButton(
            master=self.button_frame,
            text="Lanjutkan →",
            width=100,
            border_width=1,
            command=lambda: self.controller.show_page("ProcessingPage"),
        )
        self.btn_continue.pack(side="right", padx=30)

        self.btn_back = ctk.CTkButton(
            master=self.button_frame,
            text="← Ganti File",
            width=100,
            fg_color="transparent",
            border_width=1,
            command=lambda: self.controller.show_page("UploadPage"),
        )
        self.btn_back.pack(side="left", padx=30)

    def load_data(self):
        path = self.controller.geotiff_path
        if path:
            self.file_info_label.configure(text=f"Path: {path}")

            image_pil = Image.open(path)
            w, h = image_pil.width, image_pil.height
            r = 300 / max(w, h)
            image_pil.resize((int(w * r), int(h * r)))

            image_ctk = ctk.CTkImage(image_pil, size=(int(w * r), int(h * r)))
            self.image_label.configure(image=image_ctk)


class ProcessingPage(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master, fg_color="transparent")
        self.controller = controller

        ctk.CTkLabel(
            master=self, text="Proses Inferensi", font=("Arial", 18, "bold")
        ).pack(pady=(50, 30))

        self.progress_bar = ctk.CTkProgressBar(
            master=self,
            width=350,
            height=10,
            border_width=1,
            border_color="#999999",
            corner_radius=3,
            orientation="horizontal",
        )
        self.progress_bar.pack(pady=(30, 2))
        self.progress_bar.set(0)

        self.progress_label = ctk.CTkLabel(master=self, text="0 dari 0 gambar")
        self.progress_label.pack(pady=(0, 30))

        self.preview_frame = ctk.CTkFrame(
            master=self,
            width=600,
            height=300,
            border_width=1,
            border_color="#8E8E8E",
            fg_color="#1E1E1E",
        )
        self.preview_frame.pack(pady=30)
        self.preview_frame.pack_propagate(False)

        self.preview_box = ctk.CTkFrame(
            master=self.preview_frame, width=300, height=300
        )
        self.preview_box.pack(side="left")
        self.preview_box.pack_propagate(False)

        self.detail_box = ctk.CTkFrame(
            master=self.preview_frame, width=300, height=300
        )
        self.detail_box.pack(side="left")
        self.detail_box.pack_propagate(False)

        self.window_pos_label = ctk.CTkLabel(
            master=self.detail_box, text="Posisi window: (0, 0)", font=("Arial", 14)
        )
        self.window_pos_label.pack(pady=(30, 10), padx=20)

        self.detection_count_label = ctk.CTkLabel(
            master=self.detail_box,
            text="Rangkaian terdeteksi: 0 Rangkaian",
            font=("Arial", 14),
        )
        self.detection_count_label.pack(padx=20)

        self.preview_image_label = ctk.CTkLabel(
            master=self.preview_box, text="Menunggu inferensi..."
        )
        self.preview_image_label.pack(expand=True)

        self.queue = queue.Queue()

    def load_data(self):
        self.progress_bar.set(0)
        self.progress_label.configure(text="0 dari 0 gambar")

        thread = threading.Thread(target=self.run_thread, daemon=True)
        thread.start()

        self.check_queue()

    def run_thread(self):
        import engine

        try:
            engine.jalankan_engine(self.controller.geotiff_path, self.queue.put)
        except Exception as e:
            self.queue.put({"fase": "error", "pesan": str(e)})

    def check_queue(self):
        while not self.queue.empty():
            data = self.queue.get()

            if data["fase"] == "inferensi":
                self.progress_bar.set(data["ke"] / data["total"])
                self.progress_label.configure(
                    text=f"{data['ke']} dari {data['total']} gambar"
                )
                self.window_pos_label.configure(
                    text=f"Posisi window: ({data['x']}, {data['y']})"
                )
                self.detection_count_label.configure(
                    text=f"Rangkaian terdeteksi: {data['deteksi']} Rangkaian"
                )

                image_pil = Image.fromarray(data["gambar"][:, :, ::-1])
                w, h = image_pil.width, image_pil.height
                r = 300 / max(w, h)
                self.image_ctk = ctk.CTkImage(
                    image_pil, size=(int(w * r), int(h * r))
                )
                self.preview_image_label.configure(image=self.image_ctk, text="")

            elif data["fase"] == "rekonstruksi":
                self.progress_label.configure(text="Rekonstruksi polygon...")

            elif data["fase"] == "ekspor":
                self.progress_label.configure(text="Georeferensi dan ekspor...")

            elif data["fase"] == "selesai":
                self.progress_label.configure(
                    text=f"Selesai! {data['jumlah']} unit KJA"
                )
                self.controller.result = data
                self.controller.save_history()
                self.controller.show_page("ResultPage")
                return

            elif data["fase"] == "error":
                self.progress_label.configure(text=f"Error: {data['pesan']}")
                return

        self.after(100, self.check_queue)


class ResultPage(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master, fg_color="transparent")
        self.controller = controller

        self.grid_columnconfigure(0, weight=1, uniform="col")
        self.grid_columnconfigure(1, weight=1, uniform="col")

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)

        self.header = ctk.CTkLabel(
            self, text="Hasil Ekstraksi Data KJA", font=("Arial", 20, "bold")
        )
        self.header.grid(row=0, column=0, columnspan=2, pady=20, padx=20, sticky="w")

        self.btn_home = ctk.CTkButton(
            master=self,
            text="Home",
            width=90,
            height=28,
            fg_color="transparent",
            border_width=1,
            command=lambda: self.controller.show_page("UploadPage"),
        )
        self.btn_home.grid(row=0, column=1, sticky="e", columnspan=2, pady=20, padx=20)

        self.map_panel = ctk.CTkFrame(self, fg_color="#1E1E1E", border_width=1)
        self.map_panel.grid(row=1, column=0, padx=(20, 10), pady=(0, 20), sticky="nsew")

        self.info_panel = ctk.CTkFrame(self, fg_color="#1E1E1E", border_width=1)
        self.info_panel.grid(
            row=1, column=1, padx=(10, 20), pady=(0, 20), sticky="nsew"
        )

        self.map_panel.grid_columnconfigure(0, weight=1)
        self.map_panel.grid_rowconfigure(0, weight=1)

        self.map_preview = ctk.CTkLabel(
            master=self.map_panel, text="Gambar hasil pemetaan"
        )
        self.map_preview.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        self.before_label = ctk.CTkLabel(
            master=self.map_panel,
            text="Total rangkaian KJA terdeteksi (sebelum rekonstruksi) : -",
            font=("Arial", 14),
        )
        self.before_label.grid(row=1, column=0, padx=20, pady=(0, 5), sticky="w")

        self.after_label = ctk.CTkLabel(
            master=self.map_panel,
            text="Total rangkaian KJA terdeteksi (setelah rekonstruksi) : -",
            font=("Arial", 14),
        )
        self.after_label.grid(row=2, column=0, padx=20, pady=(0, 5), sticky="w")

        self.area_label = ctk.CTkLabel(
            master=self.map_panel,
            text="Estimasi luasan rangkaian KJA terdeteksi : -",
            font=("Arial", 14),
        )
        self.area_label.grid(row=3, column=0, padx=20, pady=(0, 5), sticky="w")

        self.btn_png = ctk.CTkButton(
            master=self.map_panel,
            text="Download Hasil Pemetaan (PNG)",
            height=40,
            command=self.save_png,
        )
        self.btn_png.grid(row=4, column=0, padx=20, pady=20, sticky="ew")

        self.map_image = None
        self.map_panel.bind("<Configure>", self.resize_map)

        self.info_panel.grid_columnconfigure(0, weight=1)
        self.info_panel.grid_rowconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Treeview",
            background="#1E1E1E",
            foreground="white",
            font=("Arial", 11),
            fieldbackground="#1E1E1E",
            rowheight=30,
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background="#2B2B2B",
            foreground="white",
            font=("Arial", 11, "bold"),
        )
        style.map("Treeview", background=[("selected", "#1F6AA5")])

        columns = ("ID", "Lokasi (geografis)", "Lokasi (piksel)", "Estimasi Luasan")
        self.table = ttk.Treeview(self.info_panel, columns=columns, show="headings")
        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, width=100, anchor="w")
        self.table.column("ID", width=25)
        self.table.column("Lokasi (geografis)", width=170)
        self.table.grid(row=0, column=0, padx=(20, 0), pady=20, sticky="nsew")

        scroll = ctk.CTkScrollbar(self.info_panel, command=self.table.yview)
        scroll.grid(row=0, column=1, padx=(0, 20), pady=20, sticky="ns")
        self.table.configure(yscrollcommand=scroll.set)

        self.btn_geojson = ctk.CTkButton(
            master=self.info_panel,
            text="Download Data (GeoJSON)",
            height=40,
            command=lambda: self.save_file("path_geojson", ".geojson"),
        )
        self.btn_geojson.grid(
            row=1, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="ew"
        )

        self.btn_csv = ctk.CTkButton(
            master=self.info_panel,
            text="Download Data (CSV)",
            height=40,
            command=lambda: self.save_file("path_csv", ".csv"),
        )
        self.btn_csv.grid(
            row=2, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="ew"
        )

    def load_data(self):
        self.controller.state("zoomed")

        result = self.controller.result
        if result is None:
            return

        self.before_label.configure(
            text=f"Total rangkaian KJA terdeteksi (sebelum rekonstruksi) : {result['sebelum']}"
        )
        self.after_label.configure(
            text=f"Total rangkaian KJA terdeteksi (setelah rekonstruksi) : {result['jumlah']}"
        )
        self.area_label.configure(
            text=f"Estimasi luasan rangkaian KJA terdeteksi : {result['luas_total']:,.1f} m2"
        )

        self.map_image = Image.fromarray(result["peta"])
        self.resize_map()

        self.table.delete(*self.table.get_children())
        for row in result["baris"]:
            self.table.insert("", "end", values=row)

    def resize_map(self, event=None):
        if self.map_image is None:
            return
        s = self._get_widget_scaling()
        other_height = (
            self.before_label.winfo_reqheight()
            + self.after_label.winfo_reqheight()
            + self.area_label.winfo_reqheight()
            + self.btn_png.winfo_reqheight()
        ) / s + 15 + 40
        max_width = self.map_panel.winfo_width() / s - 40
        max_height = self.map_panel.winfo_height() / s - other_height - 40
        if max_width < 50 or max_height < 50:
            return
        w, h = self.map_image.size
        r = min(max_width / w, max_height / h)
        self.map_ctk_image = ctk.CTkImage(
            self.map_image, size=(int(w * r), int(h * r))
        )
        self.map_preview.configure(image=self.map_ctk_image, text="")

    def save_png(self):
        if self.controller.result is None:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png")],
            initialfile="peta_kja.png",
        )
        if path:
            self.map_image.save(path)

    def save_file(self, key, extension):
        src_path = self.controller.result[key]
        path = filedialog.asksaveasfilename(
            defaultextension=extension, initialfile=os.path.basename(src_path)
        )
        if path:
            shutil.copy(src_path, path)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.TkdndVersion = TkinterDnD._require(self)

        self.title("Jago Maninjau Extractor")
        self.geometry("640x600")

        self.geotiff_path = None
        self.result = None

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.pages = {}

        for page_class in (
            UploadPage,
            AboutPage,
            HistoryPage,
            PreviewPage,
            ProcessingPage,
            ResultPage,
        ):
            page_name = page_class.__name__
            frame = page_class(master=self, controller=self)
            self.pages[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_page("UploadPage")

    def show_page(self, page_name):
        frame = self.pages[page_name]

        if hasattr(frame, "load_data"):
            frame.load_data()

        frame.tkraise()

    def save_history(self):
        image_name = os.path.splitext(os.path.basename(self.geotiff_path))[0]
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        folder_path = os.path.join(HISTORY_DIR, f"{timestamp}_{image_name}")
        os.makedirs(folder_path, exist_ok=True)

        shutil.copy(self.geotiff_path, folder_path)
        Image.fromarray(self.result["peta"]).save(
            os.path.join(folder_path, "peta_kja.png")
        )
        shutil.copy(self.result["path_csv"], folder_path)
        shutil.copy(self.result["path_geojson"], folder_path)


if __name__ == "__main__":
    app = App()
    app.mainloop()