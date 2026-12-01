# Centro Médico Metropolitano

Aplicación web de gestión de fichas clínicas desarrollada con Django, Django REST Framework y MySQL.

## Requisitos

- Python 3.10 o superior
- MySQL 8 o MariaDB (por ejemplo, mediante XAMPP)
- Dependencias de `requirements.txt`

## Instalación local en Windows

1. Iniciar MySQL desde XAMPP.
2. Crear la base de datos `clinica_db` en phpMyAdmin con cotejamiento `utf8mb4_unicode_ci`.
3. Crear y activar un entorno virtual:

   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate
   ```

4. Instalar dependencias:

   ```powershell
   pip install -r requirements.txt
   ```

5. Revisar las variables de conexión en `clinica/settings.py` o definir las variables indicadas en `.env.example` directamente en el entorno del sistema. Django no carga automáticamente archivos `.env` en esta versión. La configuración predeterminada corresponde a XAMPP local (`root`, contraseña vacía).
6. Aplicar migraciones:

   ```powershell
   python manage.py migrate
   ```

7. Crear el usuario de acceso:

   ```powershell
   python manage.py createsuperuser
   ```

8. Ejecutar:

   ```powershell
   python manage.py runserver
   ```

9. Abrir `http://127.0.0.1:8000/login/`.

## API REST

- `POST /api/login/`: autentica y entrega token.
- `GET /api/pacientes/`: lista pacientes.
- `POST /api/pacientes/`: crea paciente.
- `GET /api/pacientes/<id>/`: consulta por ID.
- `PUT /api/pacientes/<id>/`: actualiza paciente.
- `DELETE /api/pacientes/<id>/`: elimina paciente.

Las rutas de pacientes requieren el encabezado `Authorization: Token <token>`.

## Pruebas

Con MySQL disponible y las dependencias instaladas:

```powershell
python manage.py test pacientes
```

## Nota de seguridad

La configuración predeterminada es para desarrollo local. Para producción, establece una `DJANGO_SECRET_KEY` privada, `DJANGO_DEBUG=False`, hosts permitidos y credenciales MySQL mediante variables de entorno.
