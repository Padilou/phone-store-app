
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
import uuid
import os
import sys
import uuid
import tempfile
import os
import platform
from reportlab.graphics.barcode import code128
from reportlab.graphics.shapes import Drawing
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

        
        


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # dossier temporaire utilisé par PyInstaller
    except Exception:
        base_path = os.path.abspath(".")  # mode normal (en développement)
    return os.path.join(base_path, relative_path)

class ProduitsModule(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.db = resource_path("store.db")

        self.pack(fill="both", expand=True)
        self.option_add("*Font", ("Segoe UI", 10))

        self.current_page = 0
        self.rows_per_page = 15
        self.all_data = []

        self.sort_column = None
        self.sort_reverse = False

        self.create_widgets()
        self.load_produits()

    def create_widgets(self):
        tk.Label(self, text="📦 Gestion des Produits", font=("Helvetica", 18, "bold"), bg="#1e1e1e", fg="white").pack(fill="x", pady=10)

        top = ttk.Frame(self)
        top.pack(fill="x", padx=20, pady=5)

        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(top, textvariable=self.search_var, width=30)
        search_entry.pack(side="left", padx=(0, 10))
        self.search_var.trace_add("write", lambda *args: self.filter_live())

        ttk.Button(top, text="🔍 Rechercher", command=self.load_produits, bootstyle="info").pack(side="left", padx=5)
        ttk.Button(top, text="➕ Ajouter", command=self.add_product, bootstyle="success").pack(side="left", padx=5)
        ttk.Button(top, text="✏️ Modifier", command=self.edit_product, bootstyle="warning").pack(side="left", padx=5)
        ttk.Button(top, text="Imprimer code-barres", command=self.imprimer_code_barres_selectionne, bootstyle="warning").pack(side="left", padx=5)
        ttk.Button(top, text="🗑️ Supprimer", command=self.delete_product, bootstyle="danger").pack(side="left", padx=5)

        columns = ("ID", "Nom", "Prix Achat", "Prix Vente", "Catégorie", "Stock", "Fournisseur", "Description")
        self.tree = ttk.Treeview(self, columns=columns, show="headings")
        self.tree.pack(fill="both", expand=True, padx=20, pady=(10, 0))

        scroll_y = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        scroll_y.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll_y.set)

        scroll_x = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        scroll_x.pack(fill="x", padx=20)
        self.tree.configure(xscrollcommand=scroll_x.set)

        for col in columns:
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_by_column(c))
            self.tree.column(col, anchor="center", width=120)

        pagination = ttk.Frame(self)
        pagination.pack(pady=5)

        self.prev_btn = ttk.Button(pagination, text="⬅️ Précédent", command=self.prev_page)
        self.next_btn = ttk.Button(pagination, text="Suivant ➡️", command=self.next_page)
        self.page_label = ttk.Label(pagination, text="Page 1")

        self.prev_btn.pack(side="left", padx=5)
        self.page_label.pack(side="left", padx=10)
        self.next_btn.pack(side="left", padx=5)

    def connect_db(self):
        return sqlite3.connect(self.db)
    def load_produits(self):
        conn = self.connect_db()
        c = conn.cursor()

        # Supprimer tous les produits avec stock = 0
        c.execute("DELETE FROM produits WHERE stock = 0")

        # Supprimer aussi leurs codes-barres
        c.execute("DELETE FROM codes_barres WHERE produit_id NOT IN (SELECT id FROM produits)")

        # Recharger les données après nettoyage
        c.execute("""
            SELECT p.id, p.nom, p.prix_achat, p.prix_vente, p.categorie, p.stock,
                f.nom, p.description
            FROM produits p LEFT JOIN fournisseurs f ON p.fournisseur_id = f.id
        """)
        self.all_data = c.fetchall()
        conn.commit()
        conn.close()
        self.current_page = 0
        self.update_tree()
    def update_tree(self):
        self.tree.delete(*self.tree.get_children())
        start = self.current_page * self.rows_per_page
        end = start + self.rows_per_page
        for i, row in enumerate(self.filtered_data[start:end]):
            tag = "evenrow" if i % 2 == 0 else "oddrow"
            self.tree.insert("", "end", values=row, tags=(tag,))
        self.tree.tag_configure("evenrow", background="#f0f0f0")
        self.tree.tag_configure("oddrow", background="#ffffff")
        self.page_label.config(text=f"Page {self.current_page + 1}")
    def filter_live(self):
        keyword = self.search_var.get().lower()
        if keyword:
            self.filtered_data = [
                row for row in self.all_data
                if keyword in str(row[1]).lower() or keyword in str(row[6]).lower()
            ]
        else:
            self.filtered_data = self.all_data
        self.current_page = 0
        self.update_tree()
    def next_page(self):
        if (self.current_page + 1) * self.rows_per_page < len(self.filtered_data):
            self.current_page += 1
            self.update_tree()
    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.update_tree()
    def sort_by_column(self, col):
        index = self.tree["columns"].index(col)
        self.sort_reverse = not self.sort_reverse
        self.all_data.sort(key=lambda x: x[index], reverse=self.sort_reverse)
        self.filter_live()
    def export_csv(self):
        filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if not filename:
            return
        try:
            with open(filename, "w", newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(self.tree["columns"])
                for row in self.filtered_data:
                    writer.writerow(row)
            messagebox.showinfo("Succès", "Exportation CSV réussie.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur d'export : {e}")
    def add_product(self):
        self.edit_window()
    def edit_product(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aucun produit", "Sélectionnez un produit à modifier.")
            return
        values = self.tree.item(selected[0], "values")
        messagebox.showinfo("Non pris en charge", "Modification non disponible sur cette version.")
    def delete_product(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aucun produit", "Sélectionnez un produit à supprimer.")
            return

        values = self.tree.item(selected[0], "values")
        produit_id = values[0]

        confirm = messagebox.askyesno("Confirmation", f"Supprimer le produit '{values[1]}' ? Cette action est irréversible.")
        if not confirm:
            return

        try:
            conn = self.connect_db()
            c = conn.cursor()
            # Supprimer les codes-barres associés
            c.execute("DELETE FROM codes_barres WHERE produit_id = ?", (produit_id,))
            # Supprimer le produit
            c.execute("DELETE FROM produits WHERE id = ?", (produit_id,))
            conn.commit()
            conn.close()

            messagebox.showinfo("Succès", "Produit supprimé avec succès.")
            self.load_produits()
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la suppression : {e}")
    def imprimer_code_barres_selectionne(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aucune sélection", "Veuillez sélectionner un produit.")
            return

        produit_id = self.tree.item(selected[0])["values"][0]

        conn = sqlite3.connect(self.db)
        cur = conn.cursor()

        cur.execute("SELECT code FROM codes_barres WHERE produit_id = ?", (produit_id,))
        codes = cur.fetchall()
        conn.close()

        if not codes:
            messagebox.showinfo("Aucun code-barres", "Aucun code-barres trouvé pour ce produit.")
            return

        self.print_barcodes([code[0] for code in codes])
    def edit_window(self, data=None):
        win = tk.Toplevel(self)
        win.title("Ajouter un produit")
        win.geometry("450x550")

        nom_var = tk.StringVar()
        achat_var = tk.DoubleVar()
        vente_var = tk.DoubleVar()
        cat_var = tk.StringVar(value="Smartphone")
        stock_var = tk.IntVar()
        desc_var = tk.StringVar()
        fournisseur_var = tk.StringVar()
        codes_barres = []

        def generate_codes():
            codes_barres.clear()
            for _ in range(stock_var.get()):
                codes_barres.append(str(uuid.uuid4().hex[:12]))
            messagebox.showinfo("Succès", f"{len(codes_barres)} codes générés.")
        
        def generate_codes():
            codes_barres.clear()
            for _ in range(stock_var.get()):
                codes_barres.append(str(uuid.uuid4().hex[:12]))
            messagebox.showinfo("Succès", f"{len(codes_barres)} codes générés.")

        def print_barcodes(self, codes_barcres, produit_nom):
        

            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
                c = canvas.Canvas(temp_file.name, pagesize=A4)
                width, height = A4
                x = 50
                y = height - 100
                for i, code in enumerate(codes_barcres):
                    code_img = code['image']
                    if code_img:
                        c.drawInlineImage(code_img, x, y, width=200, height=50)
                        c.drawString(x, y - 10, f"{produit_nom} - {code['code']} - {code['prix']} DA")
                        y -= 80
                        if y < 100:
                            y = height - 100
                            c.showPage()
                c.save()

                # Ouvrir le fichier PDF pour impression manuelle
                try:
                    os.startfile(temp_file.name)  # Affiche le PDF pour que tu puisses l'imprimer manuellement
                except Exception as e:
                    print(f"Erreur lors de l'ouverture du fichier : {e}")


        ttk.Label(win, text="Nom").pack()
        ttk.Entry(win, textvariable=nom_var).pack(fill="x", padx=20)

        ttk.Label(win, text="Prix Achat (DA)").pack()
        ttk.Entry(win, textvariable=achat_var).pack(fill="x", padx=20)

        ttk.Label(win, text="Prix Vente (DA)").pack()
        ttk.Entry(win, textvariable=vente_var).pack(fill="x", padx=20)

        ttk.Label(win, text="Catégorie").pack()
        ttk.Combobox(win, textvariable=cat_var, values=["Smartphone", "Accessoire"], state="readonly").pack(fill="x", padx=20)

        ttk.Label(win, text="Stock").pack()
        ttk.Entry(win, textvariable=stock_var).pack(fill="x", padx=20)

        ttk.Label(win, text="Fournisseur").pack()
        conn = self.connect_db()
        c = conn.cursor()
        c.execute("SELECT id, nom FROM fournisseurs")
        fournisseurs = c.fetchall()
        conn.close()
        fournisseurs_dict = {f"{nom} (ID {fid})": fid for fid, nom in fournisseurs}
        menu_fournisseur = ttk.Combobox(win, textvariable=fournisseur_var, values=list(fournisseurs_dict.keys()))
        menu_fournisseur.pack(fill="x", padx=20)

        ttk.Label(win, text="Description (optionnel)").pack()
        ttk.Entry(win, textvariable=desc_var).pack(fill="x", padx=20, pady=5)

        ttk.Button(win, text="🔁 Générer codes-barres", command=generate_codes).pack(pady=10)
        ttk.Button(win, text="🖨️ Imprimer les codes-barres", command=print_barcodes, bootstyle="info").pack(pady=5)


        def save():
            nom = nom_var.get()
            prix_achat = achat_var.get()
            prix_vente = vente_var.get()
            categorie = cat_var.get()
            stock = stock_var.get()
            desc = desc_var.get()
            fourn_id = fournisseurs_dict.get(fournisseur_var.get())

            if not all([nom, prix_achat, prix_vente, categorie, stock]):
                messagebox.showerror("Erreur", "Tous les champs sont requis sauf description/fournisseur.")
                return
            if not codes_barres:
                messagebox.showerror("Erreur", "Cliquez sur 'Générer codes-barres'.")
                return

            conn = self.connect_db()
            c = conn.cursor()
            c.execute("""
                INSERT INTO produits (nom, prix_achat, prix_vente, categorie, stock, fournisseur_id, description)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (nom, prix_achat, prix_vente, categorie, stock, fourn_id, desc))
            produit_id = c.lastrowid

            for code in codes_barres:
                c.execute("INSERT INTO codes_barres (produit_id, code) VALUES (?, ?)", (produit_id, code))

            conn.commit()
            conn.close()
            win.destroy()
            self.load_produits()

        ttk.Button(win, text="💾 Enregistrer", command=save, bootstyle="success").pack(pady=20)
    @property
    def filtered_data(self):
        keyword = self.search_var.get().lower()
        return [
            row for row in self.all_data
            if keyword in str(row[1]).lower() or keyword in str(row[6]).lower()
        ] if keyword else self.all_data


