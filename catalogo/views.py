from django.shortcuts import render
from .models import Producto, Categoria

def lista_productos(request):
    # Traemos TODAS las categorías de la base de datos
    categorias_de_la_base = Categoria.objects.all()
    
    # Se las mandamos a tu página web
    contexto = {
        'categorias': categorias_de_la_base
    }
    return render(request, 'catalogo/lista_productos.html', contexto)