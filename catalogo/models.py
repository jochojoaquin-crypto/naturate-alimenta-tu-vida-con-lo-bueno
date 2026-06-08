from django.db import models

# 1. Creamos la tabla para las Secciones (Granolas, Semillas, etc.)
class Categoria(models.Model):
    nombre = models.CharField(max_length=100, verbose_name="Nombre de la Sección")
    
    # Línea nueva: un campito para ponerle número (1, 2, 3...)
    orden = models.IntegerField(default=0, verbose_name="Orden de aparición")

    # Instrucción para que Django ordene siempre por ese número
    class Meta:
        ordering = ['orden']

    def __str__(self):
        return self.nombre

# 2. Actualizamos el Producto para conectarlo con su Sección
class Producto(models.Model):
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Sección")
    nombre = models.CharField(max_length=200, verbose_name="Nombre del Producto")
    descripcion = models.TextField(verbose_name="Descripción o Ingredientes", blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio ($)")
    imagen_url = models.URLField(max_length=1000, null=True, blank=True, verbose_name="Enlace de la foto (URL)")
    def __str__(self):
        return self.nombre