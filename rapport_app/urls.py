from django.urls import path
from .views import *


urlpatterns = [ 
    path('products/analysis/', product_analysis, name='product_analysis'),
    path('products/export/pdf/', export_analysis_pdf, name='export_analysis_pdf'),
    path('products/export/excel/', export_analysis_excel, name='export_analysis_excel'),
    path('products_export_rapport_pdf/', export_full_report_pdf, name='export_analysis_rapport_pdf'),
]