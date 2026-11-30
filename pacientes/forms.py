
from django import forms
from .models import Paciente
from .validators import normalizar_rut
import re


class BasePacienteForm(forms.ModelForm):

    class Meta:
        model = Paciente

        fields = [
            'rut',
            'nombre',
            'edad',
            'genero',
            'telefono',
            'correo',
            'diagnostico',
            'costo_consulta',
        ]

        widgets = {
            'rut': forms.TextInput(attrs={
                'class': 'form-control',
                'required': True,
                'placeholder': '1000005-K',
                'maxlength': '12',
                'autocomplete': 'off',
            }),

            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'required': True,
                'placeholder': 'Ej: Juan Pérez',
                'maxlength': '30',
            }),

            'edad': forms.TextInput(attrs={
                'class': 'form-control',
                'required': True,
                'inputmode': 'numeric',
                'pattern': r'\d{1,3}',
                'maxlength': '3',
                'placeholder': '0 - 100',
            }),

            'genero': forms.Select(attrs={
                'class': 'form-select',
                'required': True,
            }),

            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'required': True,
                'inputmode': 'tel',
                'placeholder': '912345678',
                'maxlength': '12',
            }),

            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'required': True,
                'placeholder': 'nombre@correo.cl',
                'maxlength': '20',
            }),

            'diagnostico': forms.Textarea(attrs={
                'class': 'form-control',
                'required': True,
                'rows': 3,
                'placeholder': 'Descripción del diagnóstico...',
                'maxlength': '250',
            }),

            'costo_consulta': forms.TextInput(attrs={
                'class': 'form-control',
                'required': True,
                'inputmode': 'numeric',
                'pattern': r'\d{4,6}',
                'maxlength': '6',
                'placeholder': '1000 - 500000',
            }),
        }

    def clean_rut(self):
        rut = self.cleaned_data['rut']
        return normalizar_rut(rut)

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()

        if not nombre:
            raise forms.ValidationError(
                'El nombre es obligatorio.'
            )

        if len(nombre) < 2:
            raise forms.ValidationError(
                'El nombre debe tener al menos 2 caracteres.'
            )

        if not re.fullmatch(
            r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ\s'-]+",
            nombre
        ):
            raise forms.ValidationError(
                'El nombre solo puede contener letras, espacios, '
                'guiones y apóstrofes.'
            )

        return nombre

    def clean_edad(self):
        edad = self.cleaned_data['edad']

        if edad < 0 or edad > 100:
            raise forms.ValidationError(
                'La edad debe estar entre 0 y 100 años.'
            )

        return edad

    def clean_telefono(self):
        telefono = self.cleaned_data['telefono'].strip()

        patron = r'^(\+?56)?\s?0?9\s?[0-9]{8}$'

        if not re.fullmatch(patron, telefono):
            raise forms.ValidationError(
                'Ingrese un teléfono móvil chileno válido. '
                'Ejemplo: 912345678 o +56912345678.'
            )

        return telefono

    def clean_correo(self):
        correo = self.cleaned_data['correo'].strip().lower()

        if not correo:
            raise forms.ValidationError(
                'El correo electrónico es obligatorio.'
            )

        if not re.fullmatch(
            r'[^@\s]+@[^@\s]+\.[^@\s]+',
            correo
        ):
            raise forms.ValidationError(
                'Ingrese un correo válido. '
                'Ejemplo: nombre@correo.cl.'
            )

        return correo

    def clean_diagnostico(self):
        diagnostico = self.cleaned_data['diagnostico'].strip()

        if not diagnostico:
            raise forms.ValidationError(
                'El diagnóstico es obligatorio.'
            )

        if len(diagnostico) > 500:
            raise forms.ValidationError(
                'El diagnóstico no puede superar los 500 caracteres.'
            )

        return diagnostico

    def clean_costo_consulta(self):
        costo = self.cleaned_data['costo_consulta']

        if costo < 1000 or costo > 500000:
            raise forms.ValidationError(
                'El costo debe estar entre $1.000 y $500.000.'
            )

        return costo


class PacienteCrearForm(BasePacienteForm):
    pass


class PacienteEditarForm(BasePacienteForm):
    pass
