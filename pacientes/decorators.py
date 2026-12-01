from functools import wraps
from django.shortcuts import redirect
from django.contrib.auth import logout as django_logout
from django.utils import timezone
from .models import SesionClinica


def sesion_clinica_requerida(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        if not request.session.session_key:
            request.session.save()
        session_key = request.session.session_key

        sesion_revocada = SesionClinica.objects.filter(
            session_key=session_key,
            activa=False
        ).exists()

        if sesion_revocada:
            django_logout(request)
            return redirect('login')

        SesionClinica.objects.get_or_create(
            session_key=session_key,
            defaults={
                'usuario': request.user,
                'activa': True,
                'fecha_expiracion': timezone.now() + timezone.timedelta(days=1),
            }
        )

        return view_func(request, *args, **kwargs)

    return _wrapped_view