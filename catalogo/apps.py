from django.apps import AppConfig


class CatalogoConfig(AppConfig):
    name = 'catalogo'
    verbose_name = 'Catálogo'
    # La base online usa IDs AutoField (ver migración 0006); se fija acá para
    # que Django 5 (servidor) y Django 6 (PC) generen lo mismo.
    default_auto_field = 'django.db.models.AutoField'
