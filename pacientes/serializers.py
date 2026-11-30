
from rest_framework import serializers
from django.core.exceptions import ValidationError as DjangoValidationError
import re

from .models import Paciente
from .validators import normalizar_rut


class PacienteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Paciente
        fields = [
            'id',
            'rut',
            'nombre',
            'edad',
            'genero',
            'correo',
            'telefono',
            'diagnostico',
            'costo_consulta',
            'fecha_ingreso',
        ]
        read_only_fields = ['id', 'fecha_ingreso']

    def validate_rut(self, value):
        try:
            return normalizar_rut(value)
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages)

    def validate_nombre(self, value):
        nombre = value.strip()

        if len(nombre) < 2:
            raise serializers.ValidationError(
                "El nombre debe tener al menos 2 caracteres."
            )

        if not re.fullmatch(
            r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ\s'-]+",
            nombre
        ):
            raise serializers.ValidationError(
                "El nombre solo puede contener letras, espacios, "
                "guiones y apóstrofes."
            )

        return nombre

    def validate_edad(self, value):
        if not 0 <= value <= 100:
            raise serializers.ValidationError(
                "La edad debe estar comprendida entre 0 y 100 años."
            )
        return value

    def validate_genero(self, value):
        opciones = dict(Paciente.OPCIONES_GENERO)

        if value not in opciones:
            raise serializers.ValidationError(
                "Seleccione una opción de género válida."
            )

        return value

    def validate_telefono(self, value):
        telefono = value.strip()

        patron = r'^(\+?56)?\s?0?9\s?[0-9]{8}$'

        if not re.fullmatch(patron, telefono):
            raise serializers.ValidationError(
                "Ingrese un teléfono móvil chileno válido."
            )

        return telefono

    def validate_correo(self, value):
        correo = value.strip().lower()

        if len(correo) > 20:
            raise serializers.ValidationError(
                "El correo no puede superar los 50 caracteres."
            )

        return correo

    def validate_diagnostico(self, value):
        diagnostico = value.strip()

        if not diagnostico:
            raise serializers.ValidationError(
                "El diagnóstico es obligatorio."
            )

        if len(diagnostico) > 250:
            raise serializers.ValidationError(
                "El diagnóstico no puede superar los 500 caracteres."
            )

        return diagnostico

    def validate_costo_consulta(self, value):
        if not 1000 <= value <= 500000:
            raise serializers.ValidationError(
                "El costo de la consulta debe estar entre $1.000 y $500.000."
            )
        return value
