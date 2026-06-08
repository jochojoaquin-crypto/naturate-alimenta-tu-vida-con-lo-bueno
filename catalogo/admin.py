from django.contrib import admin
from .models import Producto, Categoria

# Habilitamos ambas tablas en el panel de control
admin.site.register(Categoria)
admin.site.register(Producto)