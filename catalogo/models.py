from django.db import models


class Categoria(models.Model):
    """Secciones del catálogo (Granolas, Semillas, etc.)."""

    nombre = models.CharField(max_length=100, verbose_name="Nombre de la Sección")
    orden = models.IntegerField(default=0, verbose_name="Orden de aparición")
    activa = models.BooleanField(
        default=True,
        verbose_name="Visible en la página",
        help_text="Destildá para ocultar la sección entera sin borrarla.",
    )

    class Meta:
        ordering = ['orden', 'nombre']
        verbose_name = "Sección"
        verbose_name_plural = "Secciones"

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Sección",
    )
    nombre = models.CharField(max_length=200, verbose_name="Nombre del Producto")
    descripcion = models.TextField(verbose_name="Descripción o Ingredientes", blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio ($)")
    imagen = models.ImageField(
        upload_to='productos/',
        null=True,
        blank=True,
        verbose_name="Foto (subir archivo)",
        help_text="Si subís una foto, se usa esta en lugar del enlace.",
    )
    imagen_url = models.URLField(
        max_length=1000,
        null=True,
        blank=True,
        verbose_name="Enlace de la foto (URL)",
    )
    disponible = models.BooleanField(
        default=True,
        verbose_name="Hay stock",
        help_text="Si lo destildás, el producto se muestra como 'Sin stock' y no se puede pedir.",
    )
    destacado = models.BooleanField(
        default=False,
        verbose_name="Destacado",
        help_text="Muestra una etiqueta 'Recomendado' en la tarjeta.",
    )
    orden = models.IntegerField(default=0, verbose_name="Orden dentro de la sección")
    actualizado = models.DateTimeField(auto_now=True, verbose_name="Última modificación")

    class Meta:
        ordering = ['orden', 'nombre']
        verbose_name = "Producto"
        verbose_name_plural = "Productos"

    def __str__(self):
        return self.nombre

    @property
    def foto(self):
        """URL de la foto a mostrar: primero la subida, después el enlace."""
        if self.imagen:
            return self.imagen.url
        return self.imagen_url or ''
