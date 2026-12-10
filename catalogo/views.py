from django.conf import settings
from django.db.models import Prefetch
from django.shortcuts import render

from .models import Categoria, Producto


def lista_productos(request):
    categorias = (
        Categoria.objects.filter(activa=True)
        .prefetch_related(
            Prefetch('producto_set', queryset=Producto.objects.order_by('-disponible', 'orden', 'nombre'))
        )
    )
    # Solo secciones que tengan al menos un producto
    categorias = [c for c in categorias if c.producto_set.all()]

    contexto = {
        'categorias': categorias,
        'whatsapp': settings.WHATSAPP_NUMERO,
    }
    return render(request, 'catalogo/lista_productos.html', contexto)
