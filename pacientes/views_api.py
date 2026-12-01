from datetime import timedelta
from django.conf import settings
from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, serializers
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, inline_serializer

from .models import Paciente, SesionClinica
from .serializers import PacienteSerializer


class LoginAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [AnonRateThrottle]

    @extend_schema(
        summary="Autenticación JWT e inicio de sesión persistente",
        description="Valida credenciales, genera access y refresh tokens JWT, crea la cookie de sesión persistente (1 día) y la registra en MySQL.",
        request=inline_serializer(
            name='LoginRequest',
            fields={
                'username': serializers.CharField(),
                'password': serializers.CharField(),
            }
        ),
        responses={200: inline_serializer(
            name='LoginResponse',
            fields={
                'access': serializers.CharField(),
                'refresh': serializers.CharField(),
                'username': serializers.CharField(),
                'session_key': serializers.CharField(),
                'mensaje': serializers.CharField(),
            }
        )}
    )
    def post(self, request):
        username = request.data.get('username', '').strip()
        password = request.data.get('password', '')

        if not username or not password:
            return Response(
                {'error': 'Debe ingresar usuario y contraseña.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if len(username) > 20 or len(password) > 12:
            return Response(
                {'error': 'El usuario no puede superar 20 caracteres y la contraseña 12 caracteres.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and user.is_active:
            django_login(request._request, user)
            request._request.session.set_expiry(settings.SESSION_COOKIE_AGE)
            request._request.session.save()
            session_key = request._request.session.session_key

            expiracion = timezone.now() + timedelta(seconds=settings.SESSION_COOKIE_AGE)
            SesionClinica.objects.update_or_create(
                session_key=session_key,
                defaults={
                    'usuario': user,
                    'activa': True,
                    'fecha_expiracion': expiracion,
                    'fecha_cierre': None,
                }
            )

            refresh = RefreshToken.for_user(user)

            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'token': str(refresh.access_token),
                'username': user.username,
                'session_key': session_key,
                'mensaje': 'Autenticación JWT y sesión persistente iniciadas correctamente.'
            }, status=status.HTTP_200_OK)

        return Response(
            {
                'error': 'Credenciales inválidas. Verifique usuario y contraseña.'
            },
            status=status.HTTP_400_BAD_REQUEST
        )


class LogoutAPIView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Cierre de sesión y revocación de JWT",
        description="Envía el refresh token a Blacklist, marca la sesión como revocada en MySQL y destruye la cookie de sesión.",
        request=inline_serializer(
            name='LogoutRequest',
            fields={
                'refresh': serializers.CharField(),
            }
        )
    )
    def post(self, request):
        refresh_token = request.data.get('refresh')
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass

        session_key = request._request.session.session_key
        if session_key:
            sesion = SesionClinica.objects.filter(session_key=session_key, activa=True).first()
            if sesion:
                sesion.revocar()

        django_logout(request._request)

        return Response(
            {'mensaje': 'Sesión cerrada y token invalidado correctamente.'},
            status=status.HTTP_200_OK
        )


class PacienteListCreateAPIView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Listar fichas clínicas de pacientes",
        responses={200: PacienteSerializer(many=True)}
    )
    def get(self, request):
        pacientes = Paciente.objects.all().order_by('-id')
        serializer = PacienteSerializer(pacientes, many=True)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @extend_schema(
        summary="Registrar nuevo ingreso clínico",
        request=PacienteSerializer,
        responses={201: PacienteSerializer}
    )
    def post(self, request):
        serializer = PacienteSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class PacienteDetailAPIView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Obtener detalle de paciente por ID",
        responses={200: PacienteSerializer}
    )
    def get(self, request, pk):
        paciente = get_object_or_404(Paciente, pk=pk)
        serializer = PacienteSerializer(paciente)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @extend_schema(
        summary="Actualizar ficha clínica de paciente",
        request=PacienteSerializer,
        responses={200: PacienteSerializer}
    )
    def put(self, request, pk):
        paciente = get_object_or_404(Paciente, pk=pk)
        serializer = PacienteSerializer(
            paciente,
            data=request.data
        )

        if serializer.is_valid():
            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    @extend_schema(
        summary="Actualizar parcialmente ficha clínica de paciente",
        request=PacienteSerializer,
        responses={200: PacienteSerializer}
    )
    def patch(self, request, pk):
        paciente = get_object_or_404(Paciente, pk=pk)
        serializer = PacienteSerializer(
            paciente,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    @extend_schema(
        summary="Eliminar ficha clínica de paciente",
        responses={204: None}
    )
    def delete(self, request, pk):
        paciente = get_object_or_404(Paciente, pk=pk)
        paciente.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )