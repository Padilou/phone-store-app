import tkinter as tk
from ttkbootstrap import ttk
from PIL import Image, ImageTk
import os

class DashboardModule(ttk.Frame):
    def __init__(self, parent, switch_module_callback=None):
        super().__init__(parent)
        self.switch_module_callback = switch_module_callback
        self.pack(fill="both", expand=True)
        self.option_add("*Font", ("Segoe UI", 11))

        self.bg_label = None
        self.image = None

        self.bind("<Configure>", self.resize_background)

    def resize_background(self, event=None):
        logo_path = os.path.join(os.getcwd(), "logo.png")  # Le logo.jpg doit exister

        if os.path.exists(logo_path):
            try:
                img = Image.open(logo_path)
                img = img.resize((self.winfo_width(), self.winfo_height()))
                self.image = ImageTk.PhotoImage(img)

                if self.bg_label is None:
                    self.bg_label = ttk.Label(self, image=self.image)
                    self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                else:
                    self.bg_label.configure(image=self.image)
                    self.bg_label.image = self.image

            except Exception as e:
                print(f"Erreur lors du chargement du fond : {e}")
