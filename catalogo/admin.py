from decimal import Decimal, ROUND_HALF_UP

from django import forms
from django.contrib import admin, messages
from django.db.models import Count
from django.shortcuts import render
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from .models import Categoria, Producto

# ---------------------------------------------------------------------------
# Textos del panel
# ---------------------------------------------------------------------------
admin.site.site_header = "Naturate · Panel de administración"
admin.site.site_title = "Naturate admin"
admin.site.index_title = "¿Qué querés actualizar hoy?"
admin.site.site_url = "/"
admin.site.enable_nav_sidebar = False


def _miniatura(url, size=48):
    if not url:
        return mark_safe('<span style="color:#999">Sin foto</span>')
    return format_html(
        '<img src="{}" style="width:{}px;height:{}px;object-fit:cover;border-radius:6px;" loading="lazy">',
        url, size, size,
    )


# ---------------------------------------------------------------------------
# Acción: aumentar / bajar precios por porcentaje
# ---------------------------------------------------------------------------
REDONDEOS = [
    ('1', 'Sin redondear'),
    ('10', 'Redondear a $10'),
    ('50', 'Redondear a $50'),
    ('100', 'Redondear a $100'),
]


TIPOS = [
    ('pct', 'Porcentaje (%)'),
    ('monto', 'Monto fijo ($)'),
]


class AjustePreciosForm(forms.Form):
    tipo = forms.ChoiceField(label="Tipo de ajuste", choices=TIPOS, initial='pct')
    porcentaje = forms.DecimalField(
        label="Valor",
        max_digits=10,
        decimal_places=2,
        help_text="Porcentaje: 10 sube 10%, -5 baja 5%. Monto fijo: 2000 suma $2.000 a cada producto.",
    )
    redondeo = forms.ChoiceField(label="Redondeo", choices=REDONDEOS, initial='100')


def _nuevo_precio(precio, valor, redondeo, tipo='pct'):
    if tipo == 'monto':
        nuevo = precio + valor
    else:
        nuevo = precio * (Decimal(100) + valor) / Decimal(100)
    paso = Decimal(redondeo)
    nuevo = (nuevo / paso).quantize(Decimal('1'), rounding=ROUND_HALF_UP) * paso
    return max(nuevo, Decimal('0'))


@admin.action(description="💲 Ajustar precio por porcentaje")
def ajustar_precios(modeladmin, request, queryset):
    if 'porcentaje' in request.POST:
        form = AjustePreciosForm(request.POST)
        if 'aplicar' in request.POST and form.is_valid():
            val = form.cleaned_data['porcentaje']
            red = form.cleaned_data['redondeo']
            tipo = form.cleaned_data['tipo']
            for p in queryset:
                p.precio = _nuevo_precio(p.precio, val, red, tipo)
                p.save(update_fields=['precio', 'actualizado'])
            detalle = f"${val:,.0f}".replace(',', '.') if tipo == 'monto' else f"un {val}%"
            modeladmin.message_user(
                request,
                f"Listo: se ajustaron {queryset.count()} precios ({detalle}).",
                messages.SUCCESS,
            )
            return None
    else:
        form = AjustePreciosForm()

    # Vista previa con el valor cargado (o 10% por defecto)
    val_preview, red_preview, tipo_preview = Decimal('10'), '100', 'pct'
    if form.is_bound and form.is_valid():
        val_preview = form.cleaned_data['porcentaje']
        red_preview = form.cleaned_data['redondeo']
        tipo_preview = form.cleaned_data['tipo']
    preview = [(p, _nuevo_precio(p.precio, val_preview, red_preview, tipo_preview)) for p in queryset[:15]]
    pct_preview = f"+${val_preview:,.0f}".replace(',', '.') if tipo_preview == 'monto' else f"{val_preview}%"

    return render(request, 'admin/catalogo/ajustar_precios.html', {
        **modeladmin.admin_site.each_context(request),
        'title': 'Ajustar precios',
        'form': form,
        'productos': queryset,
        'preview': preview,
        'pct_preview': pct_preview,
        'opts': modeladmin.model._meta,
        'action_checkbox_name': admin.helpers.ACTION_CHECKBOX_NAME,
    })


@admin.action(description="✅ Marcar con stock")
def marcar_disponible(modeladmin, request, queryset):
    n = queryset.update(disponible=True)
    modeladmin.message_user(request, f"{n} productos marcados con stock.", messages.SUCCESS)


@admin.action(description="⛔ Marcar sin stock")
def marcar_sin_stock(modeladmin, request, queryset):
    n = queryset.update(disponible=False)
    modeladmin.message_user(request, f"{n} productos marcados sin stock.", messages.WARNING)


@admin.action(description="📋 Duplicar productos seleccionados")
def duplicar(modeladmin, request, queryset):
    for p in queryset:
        p.pk = None
        p.nombre = f"{p.nombre} (copia)"
        p.save()
    modeladmin.message_user(request, f"{queryset.count()} productos duplicados.", messages.SUCCESS)


# ---------------------------------------------------------------------------
# Productos
# ---------------------------------------------------------------------------
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('miniatura', 'nombre', 'categoria', 'precio', 'disponible', 'destacado', 'orden', 'actualizado')
    list_display_links = ('miniatura', 'nombre')
    list_editable = ('categoria', 'precio', 'disponible', 'destacado', 'orden')
    list_filter = ('categoria', 'disponible', 'destacado')
    search_fields = ('nombre', 'descripcion')
    list_per_page = 100
    list_select_related = ('categoria',)
    ordering = ('categoria__orden', 'orden', 'nombre')
    actions = [ajustar_precios, marcar_disponible, marcar_sin_stock, duplicar]
    save_on_top = True
    save_as = True
    readonly_fields = ('vista_previa', 'actualizado')
    fieldsets = (
        (None, {
            'fields': ('nombre', 'categoria', 'precio', 'descripcion'),
        }),
        ('Foto', {
            'fields': ('vista_previa', 'imagen', 'imagen_url'),
            'description': 'Podés subir una foto desde tu celu/PC o pegar el enlace de una imagen.',
        }),
        ('Visibilidad', {
            'fields': ('disponible', 'destacado', 'orden', 'actualizado'),
        }),
    )

    @admin.display(description="Foto")
    def miniatura(self, obj):
        return _miniatura(obj.foto)

    @admin.display(description="Vista previa")
    def vista_previa(self, obj):
        return _miniatura(obj.foto, size=180) if obj and obj.pk else "—"


# ---------------------------------------------------------------------------
# Secciones (con sus productos adentro)
# ---------------------------------------------------------------------------
class ProductoInline(admin.TabularInline):
    model = Producto
    fields = ('miniatura', 'nombre', 'precio', 'disponible', 'orden')
    readonly_fields = ('miniatura',)
    extra = 0
    show_change_link = True
    ordering = ('orden', 'nombre')

    @admin.display(description="Foto")
    def miniatura(self, obj):
        return _miniatura(obj.foto, size=36)


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'orden', 'activa', 'cantidad_productos')
    list_editable = ('orden', 'activa')
    search_fields = ('nombre',)
    inlines = [ProductoInline]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_cant=Count('producto'))

    @admin.display(description="Productos", ordering='_cant')
    def cantidad_productos(self, obj):
        return obj._cant
