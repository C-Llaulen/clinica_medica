from django.contrib import admin
from .models import Paciente, SesionClinica


@admin.register(Paciente)
class PacienteAdmin(admin.ModelAdmin):
    list_display = ('rut', 'nombre', 'edad', 'genero', 'costo_consulta', 'fecha_ingreso')
    search_fields = ('rut', 'nombre')


@admin.register(SesionClinica)
class SesionClinicaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'session_key', 'activa', 'fecha_inicio', 'fecha_expiracion', 'fecha_cierre')
    list_filter = ('activa',)
    search_fields = ('usuario__username', 'session_key')