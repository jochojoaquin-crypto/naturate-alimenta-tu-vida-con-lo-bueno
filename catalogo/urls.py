from django.urls import path
from . import views # Importamos las vistas que acabamos de crear

# Aquí definimos las direcciones web de esta app
urlpatterns = [
    # Cuando el usuario entre a la ruta vacía (el inicio de la tienda), ejecuta la vista 'lista_productos'
    path('', views.lista_productos, name='lista_productos'),
]