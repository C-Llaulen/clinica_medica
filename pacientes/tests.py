
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token
from rest_framework import status

from .models import Paciente
from .validators import normalizar_rut


class ValidadorRutTests(TestCase):

    def test_acepta_rut_con_digito_verificador_correcto(self):
        self.assertEqual(normalizar_rut("12.345.678-5"), "12345678-5")
        self.assertEqual(normalizar_rut("12345678-5"), "12345678-5")

    def test_acepta_k_mayuscula(self):
        self.assertEqual(normalizar_rut("6000000-K"), "6000000-K")

    def test_acepta_k_minuscula_y_la_normaliza(self):
        self.assertEqual(normalizar_rut("6000000-k"), "6000000-K")

    def test_rechaza_digito_verificador_incorrecto(self):
        with self.assertRaises(ValidationError):
            normalizar_rut("12345678-9")

    def test_rechaza_k_incorrecta(self):
        with self.assertRaises(ValidationError):
            normalizar_rut("12345678-K")

    def test_rechaza_formato_invalido(self):
        with self.assertRaises(ValidationError):
            normalizar_rut("ABC-123")


class PacienteAPITests(TestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="prueba",
            password="ClaveSegura123!"
        )

        self.token = Token.objects.create(user=self.user)
        self.client = APIClient()
        self.url = reverse('api_pacientes_list_create')

        self.payload = {
            "rut": "12345678-5",
            "nombre": "Paciente Prueba",
            "edad": 30,
            "genero": "O",
            "correo": "prueba@example.com",
            "telefono": "912345678",
            "diagnostico": "Control general",
            "costo_consulta": 15000,
        }

    def autenticar(self):
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.token.key}"
        )

    def test_api_rechaza_token_ausente(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_api_rechaza_token_invalido(self):
        self.client.credentials(
            HTTP_AUTHORIZATION="Token token-invalido"
        )

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_get_lista_pacientes(self):
        self.autenticar()
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json(), [])

    def test_post_crea_paciente(self):
        self.autenticar()

        response = self.client.post(
            self.url,
            self.payload,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )
        self.assertEqual(Paciente.objects.count(), 1)

    def test_post_acepta_rut_terminado_en_k(self):
        self.autenticar()

        payload = {
            **self.payload,
            "rut": "6000000-k"
        }

        response = self.client.post(
            self.url,
            payload,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        paciente = Paciente.objects.get(rut="6000000-K")
        self.assertEqual(paciente.rut, "6000000-K")

    def test_post_rechaza_rut_con_dv_incorrecto(self):
        self.autenticar()

        payload = {
            **self.payload,
            "rut": "12345678-9"
        }

        response = self.client.post(
            self.url,
            payload,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_post_rechaza_correo_mayor_a_20_caracteres(self):
        self.autenticar()

        payload = {
            **self.payload,
            "correo": "correo.demasiado.largo@example.com"
        }

        response = self.client.post(
            self.url,
            payload,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_post_rechaza_diagnostico_mayor_a_250_caracteres(self):
        self.autenticar()

        payload = {
            **self.payload,
            "diagnostico": "A" * 251
        }

        response = self.client.post(
            self.url,
            payload,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_post_acepta_diagnostico_de_250_caracteres(self):
        self.autenticar()

        payload = {
            **self.payload,
            "diagnostico": "A" * 250
        }

        response = self.client.post(
            self.url,
            payload,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    def test_put_actualiza_paciente(self):
        self.autenticar()

        paciente = Paciente.objects.create(**self.payload)

        response = self.client.put(
            reverse('api_pacientes_detail', args=[paciente.pk]),
            {
                **self.payload,
                "nombre": "Nombre Actualizado"
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        paciente.refresh_from_db()

        self.assertEqual(
            paciente.nombre,
            "Nombre Actualizado"
        )

    def test_delete_elimina_y_responde_204_sin_contenido(self):
        self.autenticar()

        paciente = Paciente.objects.create(**self.payload)

        response = self.client.delete(
            reverse('api_pacientes_detail', args=[paciente.pk])
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )
        self.assertEqual(response.content, b'')

        self.assertFalse(
            Paciente.objects.filter(pk=paciente.pk).exists()
        )

    def test_get_consulta_paciente_por_id(self):
        self.autenticar()

        paciente = Paciente.objects.create(**self.payload)

        response = self.client.get(
            reverse('api_pacientes_detail', args=[paciente.pk])
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["rut"], "12345678-5")

    def test_login_api_entrega_token_y_crea_sesion(self):
        response = self.client.post(
            reverse('api_login'),
            {
                "username": "prueba",
                "password": "ClaveSegura123!"
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.json())
        self.assertTrue(response.cookies.get("sessionid"))

    def test_login_api_rechaza_credenciales_incorrectas(self):
        response = self.client.post(
            reverse('api_login'),
            {
                "username": "prueba",
                "password": "incorrecta"
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_post_rechaza_rut_duplicado(self):
        self.autenticar()

        Paciente.objects.create(**self.payload)

        response = self.client.post(
            self.url,
            self.payload,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_detalle_inexistente_responde_404(self):
        self.autenticar()

        response = self.client.get(
            reverse('api_pacientes_detail', args=[99999])
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )


class VistasWebTests(TestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="webuser",
            password="ClaveSegura123!"
        )

    def test_listado_redirige_si_no_hay_sesion(self):
        response = self.client.get(
            reverse('listar_pacientes')
        )

        self.assertEqual(response.status_code, 302)

    def test_listado_accesible_con_sesion(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('listar_pacientes')
        )

        self.assertEqual(response.status_code, 200)

    def test_ruta_editar_usa_pk_y_responde_sin_error_de_argumento(self):
        self.client.force_login(self.user)

        paciente = Paciente.objects.create(
            rut="12345678-5",
            nombre="Paciente Prueba",
            edad=30,
            genero="O",
            correo="prueba@example.com",
            telefono="912345678",
            diagnostico="Control",
            costo_consulta=15000
        )

        response = self.client.get(
            reverse('editar_paciente', args=[paciente.pk])
        )

        self.assertEqual(response.status_code, 200)
