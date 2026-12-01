from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from .validators import validar_rut, normalizar_rut


class Paciente(models.Model):
    OPCIONES_GENERO = [
        ('M', 'Masculino'),
        ('F', 'Femenino'),
        ('O', 'Otro'),
    ]

    validador_telefono = RegexValidator(
        regex=r'^(\+?56)?\s?0?9\s?[0-9]{8}$',
        message='Ingrese un teléfono móvil chileno válido (ej: 912345678 o +56912345678).'
    )

    rut = models.CharField(
        max_length=12, unique=True, validators=[validar_rut], verbose_name="RUT"
    )
    nombre = models.CharField(max_length=30, verbose_name="Nombre Completo")
    edad = models.PositiveIntegerField(
        validators=[
            MinValueValidator(0, message="La edad no puede ser menor a 0."),
            MaxValueValidator(100, message="La edad no puede ser mayor a 100 años.")
        ],
        verbose_name="Edad"
    )
    genero = models.CharField(max_length=1, choices=OPCIONES_GENERO, verbose_name="Género")
    correo = models.EmailField(max_length=20, verbose_name="Correo Electrónico")
    telefono = models.CharField(max_length=12, validators=[validador_telefono], verbose_name="Teléfono")
    diagnostico = models.TextField(max_length=250, verbose_name="Diagnóstico")
    costo_consulta = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1000, message="El costo de la consulta debe ser de al menos $1.000."),
            MaxValueValidator(500000, message="El costo de la consulta no puede superar los $500.000.")
        ],
        verbose_name="Costo de Consulta"
    )
    fecha_ingreso = models.DateField(auto_now_add=True, verbose_name="Fecha de Ingreso")

    def save(self, *args, **kwargs):
        self.rut = normalizar_rut(self.rut)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nombre} ({self.rut})"


class SesionClinica(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sesiones_clinicas',
        verbose_name="Usuario"
    )
    session_key = models.CharField(
        max_length=64,
        unique=True,
        verbose_name="ID de Sesión (Cookie)"
    )
    activa = models.BooleanField(
        default=True,
        verbose_name="Sesión Activa"
    )
    fecha_inicio = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Inicio de Sesión"
    )
    fecha_expiracion = models.DateTimeField(
        verbose_name="Fecha de Expiración"
    )
    fecha_cierre = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Fecha de Revocación / Cierre"
    )

    def esta_vigente(self):
        return self.activa and self.fecha_expiracion > timezone.now()

    def revocar(self):
        self.activa = False
        self.fecha_cierre = timezone.now()
        self.save(update_fields=['activa', 'fecha_cierre'])

    def __str__(self):
        estado = "Activa" if self.esta_vigente() else "Inactiva/Revocada"
        return f"{self.usuario.username} - {self.session_key[:10]}... ({estado})"