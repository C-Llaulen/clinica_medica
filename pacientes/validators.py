
import re
from django.core.exceptions import ValidationError


def normalizar_rut(rut):
    if not rut:
        raise ValidationError("El RUT es obligatorio.")

    rut = str(rut).strip().upper()
    rut = rut.replace(".", "").replace(" ", "")

    if not re.fullmatch(r"\d{7,8}-[0-9K]", rut):
        raise ValidationError(
            "El RUT debe tener un formato válido. Ejemplo: 12345678-5."
        )

    numero, dv = rut.split("-")

    suma = 0
    multiplicador = 2

    for digito in reversed(numero):
        suma += int(digito) * multiplicador
        multiplicador += 1

        if multiplicador > 7:
            multiplicador = 2

    resto = 11 - (suma % 11)

    if resto == 11:
        dv_calculado = "0"
    elif resto == 10:
        dv_calculado = "K"
    else:
        dv_calculado = str(resto)

    if dv != dv_calculado:
        raise ValidationError(
            "El dígito verificador del RUT no es correcto."
        )

    return f"{numero}-{dv_calculado}"


def validar_rut(rut):
    normalizar_rut(rut)
