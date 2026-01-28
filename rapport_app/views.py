from django.shortcuts import render
from store.models import Product
from vente.models import Sale
import matplotlib.pyplot as plt
from io import BytesIO
import base64
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import pandas as pd
from reportlab.lib import colors
from reportlab.platypus import  SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from collections import defaultdict
from django.utils.timezone import localtime
from store.models import Product
from vente.models import Sale
import pandas as pd
from reportlab.lib.styles import getSampleStyleSheet
import datetime
from django.db.models import Sum
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment

# Create your views here.

def export_full_report_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="rapport_complet.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4
    y = height - 2 * cm

    p.setFont("Helvetica-Bold", 16)
    p.drawString(2 * cm, y, "Rapport Complet de Stock et Ventes")
    y -= 1 * cm

    p.setFont("Helvetica", 12)
    p.drawString(2 * cm, y, f"Généré le : {datetime.date.today().strftime('%d/%m/%Y')}")
    y -= 1.5 * cm

    # Statistiques globales
    produits = Product.objects.all()
    ventes = Sale.objects.all()
    total_produits = produits.count()
    total_ventes = ventes.count()

    # Calcul du revenu total basé sur la quantité et le prix des produits
    total_revenu = ventes.aggregate(total_revenu=Sum('quantity'))['total_revenu'] or 0
    total_revenu *= sum([vente.product.price for vente in ventes])  # Multiplication par le prix du produit

    p.setFont("Helvetica-Bold", 14)
    p.drawString(2 * cm, y, "Statistiques Générales")
    y -= 1 * cm

    p.setFont("Helvetica", 12)
    p.drawString(2.5 * cm, y, f"Nombre de produits : {total_produits}")
    y -= 0.7 * cm
    p.drawString(2.5 * cm, y, f"Nombre de ventes : {total_ventes}")
    y -= 0.7 * cm
    p.drawString(2.5 * cm, y, f"Revenu total : {total_revenu} FCFA")
    y -= 1 * cm

    # Produits les plus vendus
    top_produits = ventes.values('product__name').annotate(total=Sum('quantity')).order_by('-total')[:5]
    p.setFont("Helvetica-Bold", 14)
    p.drawString(2 * cm, y, "Top 5 Produits Vendus")
    y -= 1 * cm
    p.setFont("Helvetica", 12)
    for produit in top_produits:
        p.drawString(2.5 * cm, y, f"{produit['product__name']} - {produit['total']} unités vendues")
        y -= 0.6 * cm

    y -= 1 * cm

    # Produits jamais vendus
    produits_vendus_ids = ventes.values_list('product_id', flat=True).distinct()
    jamais_vendus = produits.exclude(id__in=produits_vendus_ids)

    p.setFont("Helvetica-Bold", 14)
    p.drawString(2 * cm, y, "Produits Jamais Vendus")
    y -= 1 * cm
    p.setFont("Helvetica", 12)
    for produit in jamais_vendus:
        p.drawString(2.5 * cm, y, f"{produit.name}")
        y -= 0.6 * cm
        if y < 3 * cm:
            p.showPage()
            y = height - 2 * cm

    y -= 1 * cm

    # Stock faible
    p.setFont("Helvetica-Bold", 14)
    p.drawString(2 * cm, y, "Produits à Stock Faible (moins de 5)")
    y -= 1 * cm
    p.setFont("Helvetica", 12)
    stock_faible = produits.filter(quantity__lt=5)
    for produit in stock_faible:
        p.drawString(2.5 * cm, y, f"{produit.name} - {produit.quantity} en stock")
        y -= 0.6 * cm
        if y < 3 * cm:
            p.showPage()
            y = height - 2 * cm

    p.showPage()
    p.save()
    return response


def export_analysis_excel(request):
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = 'attachment; filename=liste_produits.xlsx'

    wb = Workbook()
    ws = wb.active
    ws.title = "Produits"

    headers = ['Nom', 'Catégorie', 'Quantité en Stock', 'Prix Unitaire']
    ws.append(headers)

    # Style des en-têtes
    for col in ws.iter_cols(min_row=1, max_row=1, min_col=1, max_col=4):
        for cell in col:
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')

    produits = Product.objects.all()
    for produit in produits:
        ws.append([
            produit.name,
            produit.category if produit.category else "N/A",
            produit.quantity,
            produit.price
        ])

    # Ajuster largeur des colonnes
    column_widths = [30, 20, 20, 15]
    for i, width in enumerate(column_widths, start=1):
        ws.column_dimensions[chr(64 + i)].width = width

    wb.save(response)
    return response

def export_analysis_pdf(request):
    source = request.GET.get('source')

    if not source:
        return HttpResponse("Le paramètre 'source' est manquant", status=400)
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    style_title = styles["Heading1"]
    style_header = styles["Heading3"]
    style_normal = styles["Normal"]

    # Titre principal
    elements.append(Paragraph("Rapport d'Analyse", style_title))
    elements.append(Spacer(1, 12))

    if source == "product_list":
        products = Product.objects.all()
        total_products = products.count()
        total_stock = sum(p.quantity for p in products)

        elements.append(Paragraph(f"Total des Produits : {total_products}", style_normal))
        elements.append(Paragraph(f"Stock Total : {total_stock}", style_normal))
        elements.append(Spacer(1, 12))
        elements.append(Paragraph("Liste des Produits", style_header))
        elements.append(Spacer(1, 6))

        # En-tête + données
        data = [["Nom", "Catégorie", "Prix", "Quantité", "Date Ajout"]]
        for p in products:
            data.append([
                p.name,
                str(p.category),
                f"{p.price}F",
                str(p.quantity),
                p.created_at.strftime("%d/%m/%Y") if p.created_at else ""
            ])

    elif source == "gestion_vente":
        sales = Sale.objects.all()
        total_sales = sales.count()
        total_paid = sum(s.total_paid for s in sales)
        total_amount = sum(s.total_price for s in sales)

        elements.append(Paragraph(f"Total des Ventes : {total_sales}", style_normal))
        elements.append(Paragraph(f"Montant Total des Ventes : {total_amount} F", style_normal))
        elements.append(Paragraph(f"Montant Total Payé : {total_paid}€", style_normal))
        elements.append(Spacer(1, 12))
        elements.append(Paragraph("Liste des Ventes", style_header))
        elements.append(Spacer(1, 6))

        # En-tête + données
        data = [["Produit", "Quantité", "Total", "Payé", "Date Vente"]]
        for s in sales:
            data.append([
                s.product.name,
                str(s.quantity),
                f"{s.total_price}FCFA",
                f"{s.total_paid}FCFA",
                localtime(s.sale_date).strftime("%d/%m/%Y")
            ])

    else:
        data = [["Erreur : Source inconnue"]]

    # Table avec style
    table = Table(data, repeatRows=1, hAlign='LEFT')
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),

        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),

        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('TOPPADDING', (0, 0), (-1, 0), 10),

        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))

    elements.append(table)
    doc.build(elements)

    filename = f"rapport_{source}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    buffer.seek(0)
    return HttpResponse(buffer, content_type='application/pdf', headers={
        'Content-Disposition': f'attachment; filename="{filename}"'
    })


def product_analysis(request):
    products = Product.objects.all()
    sales = Sale.objects.all()

    # Totaux globaux
    total_products = products.count()
    general_total_sale = sum(p.total_price for p in sales)
    general_total_paid = sum(p.total_paid for p in sales)

    # Initialisations
    Tsale, Tpaid = [], []
    total_by_product, paid_by_product = {}, {}
    no_image_products = []
    monthly_sales = defaultdict(float)
    sales_by_category = defaultdict(float)
    products_by_category = defaultdict(int)

    # Analyser chaque produit
    for product in products:
        prod_sales = sales.filter(product=product)
        total_sale = sum(s.total_price for s in prod_sales)
        total_paid = sum(s.total_paid for s in prod_sales)

        Tsale.append(total_sale)
        Tpaid.append(total_paid)
        total_by_product[product.name] = total_sale
        paid_by_product[product.name] = total_paid

        # Image
        if not product.image:
            no_image_products.append(product)

        # Catégorie
        if product.category:
            products_by_category[str(product.category)] += 1

    # Statistiques spécifiques
    product_min_stock = min(products, key=lambda p: p.quantity, default=None)
    product_max_stock = max(products, key=lambda p: p.quantity, default=None)
    product_most_sold = max(products, key=lambda p: p.quantity_sold, default=None)
    product_least_sold = min(products, key=lambda p: p.quantity_sold, default=None)

    for sale in sales:
        local_date = localtime(sale.sale_date)
        month = local_date.strftime("%B %Y")
        monthly_sales[month] += float(sale.total_paid)

        if sale.product.category:
            sales_by_category[str(sale.product.category)] += float(sale.total_paid)

    # Mois avec le plus de ventes
    best_month = max(monthly_sales.items(), key=lambda x: x[1], default=(None, 0))[0]

    # Fonction sécurisée pour générer les graphes
    def generate_graph(data, title):
        if not data:
            return None
        try:
            series = pd.Series(data)
            series = series.astype(float)
            plt.figure(figsize=(8, 5))
            series.plot(kind='bar', color='lightgreen')
            plt.title(title)
            plt.xlabel("Catégorie / Produit / Mois")
            plt.ylabel("Valeur")
            plt.tight_layout()
            buf = BytesIO()
            plt.savefig(buf, format='png')
            buf.seek(0)
            return base64.b64encode(buf.getvalue()).decode('utf-8')
        except Exception as e:
            print(f"Erreur lors du tracé de {title} : {e}")
            return None

    graph1 = generate_graph(products_by_category, "Produits par Catégorie")
    graph2 = generate_graph(sales_by_category, "Ventes par Catégorie")
    graph3 = generate_graph(monthly_sales, "Ventes par Mois")

    context = {
        'total_products': total_products,
        'general_total_sale': general_total_sale,
        'general_total_paid': general_total_paid,
        'Tsale': total_by_product,
        'Tpaid': paid_by_product,
        'product_min_stock': product_min_stock,
        'product_max_stock': product_max_stock,
        'product_most_sold': product_most_sold,
        'product_least_sold': product_least_sold,
        'no_image_products': no_image_products,
        'best_month': best_month,
        'products': products,
        'graph1': graph1,
        'graph2': graph2,
        'graph3': graph3,
    }

    return render(request, 'product_analysis.html', context)
