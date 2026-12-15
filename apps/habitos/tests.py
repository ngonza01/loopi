from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from .models import Habito, Registro, TokenApi


# Pruebas de la web (semanas 6 y 9)
class WebTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('ana', password='clave12345')
        self.otro = User.objects.create_user('beto', password='clave12345')
        self.h = Habito.objects.create(usuario=self.u, nombre='Leer')

    def test_lista_pide_login(self):
        self.assertEqual(self.client.get('/habitos/').status_code, 302)

    def test_lista_muestra_solo_habitos_propios(self):
        Habito.objects.create(usuario=self.otro, nombre='Correr')
        self.client.login(username='ana', password='clave12345')
        r = self.client.get('/habitos/')
        self.assertContains(r, 'Leer')
        self.assertNotContains(r, 'Correr')

    def test_racha_y_porcentaje(self):
        hoy = timezone.localdate()
        for i in range(3):
            Registro.objects.create(habito=self.h, fecha=hoy - timedelta(days=i))
        self.assertEqual(self.h.racha_actual(), 3)
        self.assertEqual(self.h.porcentaje_semanal(), 100)

    def test_app_movil_disponible(self):
        # la app (PWA) se sirve en /app/ junto con su lógica
        self.assertEqual(self.client.get('/app/index.html').status_code, 200)
        self.assertEqual(self.client.get('/app/app.js').status_code, 200)


# Pruebas de la API que usa la app híbrida (semana 11)
class ApiMovilTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('ana', password='clave12345', first_name='Ana')
        self.h = Habito.objects.create(usuario=self.u, nombre='Leer', meta=20, unidad='min')

    def token(self):
        r = self.client.post('/api/v1/token/', {'usuario': 'ana', 'clave': 'clave12345'},
                             content_type='application/json')
        return {'HTTP_AUTHORIZATION': 'Token ' + r.json()['token']}

    def test_login_entrega_token(self):
        r = self.client.post('/api/v1/token/', {'usuario': 'ana', 'clave': 'clave12345'},
                             content_type='application/json')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['token'], TokenApi.objects.get(usuario=self.u).clave)

    def test_login_con_clave_mala(self):
        # pantalla 02 · Error de acceso
        r = self.client.post('/api/v1/token/', {'usuario': 'ana', 'clave': 'otra'},
                             content_type='application/json')
        self.assertEqual(r.status_code, 400)

    def test_sin_token_responde_401(self):
        self.assertEqual(self.client.get('/api/v1/habitos/').status_code, 401)

    def test_get_con_sesion_de_la_web_sigue_funcionando(self):
        # compatibilidad con la API de la semana 9
        self.client.login(username='ana', password='clave12345')
        self.assertEqual(self.client.get('/api/v1/habitos/').status_code, 200)

    def test_post_con_cookie_sin_token_no_se_acepta(self):
        # la cookie de la web no sirve para escribir (protección contra CSRF)
        self.client.login(username='ana', password='clave12345')
        r = self.client.post(f'/api/v1/habitos/{self.h.pk}/registrar/')
        self.assertEqual(r.status_code, 401)

    def test_registrarse(self):
        r = self.client.post('/api/v1/registrarse/', {'usuario': 'lucia.m', 'correo': 'lucia@correo.com',
                             'clave': 'Loopi.2026x'}, content_type='application/json')
        self.assertEqual(r.status_code, 201)
        self.assertTrue(User.objects.filter(username='lucia.m').exists())

    def test_usuario_duplicado_sugiere_otro_nombre(self):
        # pantalla 04 · Usuario duplicado
        r = self.client.post('/api/v1/registrarse/', {'usuario': 'ANA', 'clave': 'Loopi.2026x'},
                             content_type='application/json')
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()['errores']['usuario'], 'Este nombre de usuario ya está en uso.')
        self.assertEqual(r.json()['sugerencia'], 'ANA24')

    def test_registrarse_con_clave_corta(self):
        r = self.client.post('/api/v1/registrarse/', {'usuario': 'carla', 'clave': '123'},
                             content_type='application/json')
        self.assertIn('clave', r.json()['errores'])

    def test_completar_y_desmarcar(self):
        t = self.token()
        r = self.client.post(f'/api/v1/habitos/{self.h.pk}/registrar/', **t)
        self.assertTrue(r.json()['cumplido_hoy'])
        r = self.client.post(f'/api/v1/habitos/{self.h.pk}/registrar/', **t)
        self.assertFalse(r.json()['cumplido_hoy'])

    def test_crear_habito_como_el_mockup(self):
        # pantalla 06: nombre, descripción, cada N y unidad de repetición
        r = self.client.post('/api/v1/habitos/', {'nombre': 'Meditar', 'descripcion': 'Respirar',
                             'cada': 3, 'repeticion': 'semana'}, content_type='application/json', **self.token())
        self.assertEqual(r.status_code, 201)
        h = Habito.objects.get(nombre='Meditar')
        self.assertEqual((h.meta, h.frecuencia, h.usuario), (3, 'semanal', self.u))

    def test_crear_habito_sin_nombre(self):
        r = self.client.post('/api/v1/habitos/', {'nombre': ''}, content_type='application/json', **self.token())
        self.assertEqual(r.status_code, 400)

    def test_editar_y_borrar(self):
        t = self.token()
        r = self.client.put(f'/api/v1/habitos/{self.h.pk}/', {'nombre': 'Leer más', 'cada': 1, 'repeticion': 'dia'},
                            content_type='application/json', **t)
        self.assertEqual(r.json()['nombre'], 'Leer más')
        self.assertEqual(Habito.objects.get(pk=self.h.pk).unidad, 'min')  # no se pierde la unidad
        self.client.delete(f'/api/v1/habitos/{self.h.pk}/', **t)
        self.assertFalse(Habito.objects.filter(pk=self.h.pk).exists())

    def test_no_se_puede_tocar_habito_ajeno(self):
        otro = User.objects.create_user('beto', password='clave12345')
        h = Habito.objects.create(usuario=otro, nombre='Correr')
        r = self.client.delete(f'/api/v1/habitos/{h.pk}/', **self.token())
        self.assertEqual(r.status_code, 404)

    def test_resumen_de_hoy_y_semana(self):
        Habito.objects.create(usuario=self.u, nombre='Caminar')
        Registro.objects.create(habito=self.h, fecha=timezone.localdate())
        r = self.client.get('/api/v1/resumen/', **self.token()).json()
        self.assertEqual((r['completados'], r['total'], r['porcentaje']), (1, 2, 50))
        self.assertEqual([d['letra'] for d in r['semana']], ['L', 'M', 'X', 'J', 'V', 'S', 'D'])
        self.assertEqual(sum(d['hoy'] for d in r['semana']), 1)
        self.assertEqual(r['usuario'], 'Ana')

    def test_salir_borra_el_token(self):
        t = self.token()
        self.client.post('/api/v1/salir/', **t)
        self.assertEqual(self.client.get('/api/v1/habitos/', **t).status_code, 401)

    def test_cors_permite_la_app_capacitor(self):
        t = self.token()
        r = self.client.get('/api/v1/habitos/', HTTP_ORIGIN='https://localhost', **t)
        self.assertEqual(r['Access-Control-Allow-Origin'], 'https://localhost')
        r = self.client.get('/api/v1/habitos/', HTTP_ORIGIN='https://pagina-mala.com', **t)
        self.assertNotIn('Access-Control-Allow-Origin', r)
