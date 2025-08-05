import os
from datetime import datetime
from reportlab.lib.pagesizes import A5
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle, SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

class FacturePrinter:
    def __init__(self, client_nom, produits, total, date=None):
        self.client_nom = client_nom or "Client Anonyme"
        self.produits = produits  # liste de tuples: (nom, quantité, prix_unitaire, total_ligne)
        self.total = total
        self.date = date or datetime.now().strftime("%d/%m/%Y %H:%M")
        self.output_dir = "factures"
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_pdf(self):
        filename = f"facture_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        path = os.path.join(self.output_dir, filename)

        doc = SimpleDocTemplate(path, pagesize=A5, rightMargin=20, leftMargin=20, topMargin=20, bottomMargin=20)
        elements = []
        styles = getSampleStyleSheet()

        # En-tête
        title = Paragraph("<b>📱 Phone Store - Facture</b>", styles['Title'])
        date_para = Paragraph(f"<b>Date :</b> {self.date}", styles['Normal'])
        client_para = Paragraph(f"<b>Client :</b> {self.client_nom}", styles['Normal'])

        elements.extend([title, Spacer(1, 12), date_para, client_para, Spacer(1, 12)])

        # Tableau des produits
        data = [["Produit", "Qté", "PU", "Total"]]
        for nom, qte, pu, total in self.produits:
            data.append([nom, str(qte), f"{pu:.2f} DA", f"{total:.2f} DA"])
        data.append(["", "", "Total TTC", f"{self.total:.2f} DA"])

        table = Table(data, colWidths=[90, 30, 50, 60])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 1), (-1, -2), colors.whitesmoke),
            ('BACKGROUND', (-2, -1), (-1, -1), colors.lightgrey),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
        ]))

        elements.append(table)
        elements.append(Spacer(1, 20))
        elements.append(Paragraph("Merci pour votre achat 🛍️", styles['Italic']))

        doc.build(elements)

        print(f"[✅] Facture générée : {path}")
        return path
