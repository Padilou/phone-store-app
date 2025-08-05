import win32print
import win32ui
from datetime import datetime

class ReceiptPrinter:
    def __init__(self, printer_name=None):
        self.printer_name = printer_name or win32print.GetDefaultPrinter()

    def print_receipt(self, vente_info):
        produit_nom = vente_info["produit"]
        client_nom = vente_info["client"]
        quantite = vente_info["quantite"]
        total = vente_info["total"]
        date = vente_info["date"]

        hprinter = win32print.OpenPrinter(self.printer_name)
        printer_info = win32print.GetPrinter(hprinter, 2)
        pdc = win32ui.CreateDC()
        pdc.CreatePrinterDC(self.printer_name)
        pdc.StartDoc("Ticket de Vente")
        pdc.StartPage()

        font = win32ui.CreateFont({
            "name": "Courier New",
            "height": 22,
            "weight": 500
        })
        pdc.SelectObject(font)

        y = 100
        pdc.TextOut(100, y, "=== 🛒 Phone Store - Reçu de Vente ===")
        y += 50
        pdc.TextOut(100, y, f"Date : {date}")
        y += 50
        pdc.TextOut(100, y, f"Client : {client_nom}")
        y += 50
        pdc.TextOut(100, y, f"Produit : {produit_nom}")
        y += 50
        pdc.TextOut(100, y, f"Quantité : {quantite}")
        y += 50
        pdc.TextOut(100, y, f"Total : {total:.2f} DA")
        y += 80
        pdc.TextOut(100, y, "Merci pour votre achat 🧾")
        y += 30
        pdc.TextOut(100, y, "------------------------------")

        pdc.EndPage()
        pdc.EndDoc()
        pdc.DeleteDC()
