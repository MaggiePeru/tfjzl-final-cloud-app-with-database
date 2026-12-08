from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Choice, Course, Enrollment, Question, Submission


class CursoBase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('ana', password='Clave#123', first_name='Ana')
        self.course = Course.objects.create(name='Python', description='Curso de Python')
        self.q1 = Question.objects.create(course=self.course, content='¿2+2?', grade=50)
        self.q1_ok = Choice.objects.create(question=self.q1, content='4', is_correct=True)
        self.q1_mal = Choice.objects.create(question=self.q1, content='5', is_correct=False)
        self.q2 = Question.objects.create(course=self.course, content='Lenguajes', grade=50)
        self.q2_a = Choice.objects.create(question=self.q2, content='Python', is_correct=True)
        self.q2_b = Choice.objects.create(question=self.q2, content='Java', is_correct=True)
        self.q2_c = Choice.objects.create(question=self.q2, content='HTML', is_correct=False)

    def matricular(self):
        return Enrollment.objects.create(user=self.user, course=self.course, mode='honor')


class CalificacionTest(CursoBase):
    def test_respuesta_exacta_suma_puntos(self):
        self.assertTrue(self.q1.is_get_score([self.q1_ok.id]))
        self.assertTrue(self.q2.is_get_score([self.q2_a.id, self.q2_b.id]))

    def test_respuesta_incompleta_no_suma(self):
        self.assertFalse(self.q2.is_get_score([self.q2_a.id]))

    def test_marcar_una_incorrecta_ademas_de_las_correctas_no_suma(self):
        self.assertFalse(self.q2.is_get_score([self.q2_a.id, self.q2_b.id, self.q2_c.id]))

    def test_ignora_opciones_de_otras_preguntas(self):
        self.assertTrue(self.q1.is_get_score([self.q1_ok.id, self.q2_c.id]))

    def test_sin_respuestas_no_suma(self):
        self.assertFalse(self.q1.is_get_score([]))


class MatriculaTest(CursoBase):
    def test_lista_de_cursos_es_publica(self):
        res = self.client.get(reverse('onlinecourse:index'))
        self.assertEqual(res.status_code, 200)

    def test_matricularse_incrementa_el_total(self):
        self.client.login(username='ana', password='Clave#123')
        self.client.get(reverse('onlinecourse:enroll', args=[self.course.id]))
        self.course.refresh_from_db()
        self.assertEqual(self.course.total_enrollment, 1)
        # Repetir no duplica la matrícula
        self.client.get(reverse('onlinecourse:enroll', args=[self.course.id]))
        self.course.refresh_from_db()
        self.assertEqual(self.course.total_enrollment, 1)
        self.assertEqual(Enrollment.objects.count(), 1)


class ExamenTest(CursoBase):
    def enviar(self, *choices):
        datos = {f'choice_{c.id}': c.id for c in choices}
        return self.client.post(reverse('onlinecourse:submit', args=[self.course.id]), datos)

    def test_requiere_iniciar_sesion(self):
        res = self.enviar(self.q1_ok)
        self.assertEqual(res.status_code, 302)
        self.assertIn('login', res.url)
        self.assertEqual(Submission.objects.count(), 0)

    def test_get_no_esta_permitido(self):
        self.client.login(username='ana', password='Clave#123')
        res = self.client.get(reverse('onlinecourse:submit', args=[self.course.id]))
        self.assertEqual(res.status_code, 405)

    def test_sin_matricula_es_rechazado(self):
        self.client.login(username='ana', password='Clave#123')
        res = self.enviar(self.q1_ok)
        self.assertEqual(res.status_code, 403)

    def test_examen_aprobado_con_puntaje_completo(self):
        self.matricular()
        self.client.login(username='ana', password='Clave#123')
        res = self.enviar(self.q1_ok, self.q2_a, self.q2_b)
        sub = Submission.objects.get()
        self.assertRedirects(res, reverse(
            'onlinecourse:show_exam_result', args=[self.course.id, sub.id]))
        resultado = self.client.get(res.url)
        self.assertEqual(resultado.context['grade'], 100)
        self.assertEqual(resultado.context['total_score'], 100)

    def test_examen_con_la_mitad_correcta(self):
        self.matricular()
        self.client.login(username='ana', password='Clave#123')
        res = self.enviar(self.q1_ok, self.q2_c)
        resultado = self.client.get(res.url)
        self.assertEqual(resultado.context['grade'], 50)

    def test_ignora_opciones_de_otro_curso_y_valores_basura(self):
        otro = Course.objects.create(name='Otro', description='x')
        pregunta = Question.objects.create(course=otro, content='?', grade=10)
        ajena = Choice.objects.create(question=pregunta, content='z', is_correct=True)
        self.matricular()
        self.client.login(username='ana', password='Clave#123')
        res = self.client.post(
            reverse('onlinecourse:submit', args=[self.course.id]),
            {'choice_1': ajena.id, 'choice_x': 'no-es-numero'},
        )
        self.assertEqual(res.status_code, 302)
        self.assertEqual(Submission.objects.get().choices.count(), 0)

    def test_resultado_inexistente_da_404(self):
        res = self.client.get(
            reverse('onlinecourse:show_exam_result', args=[self.course.id, 999]))
        self.assertEqual(res.status_code, 404)


class CuentasTest(CursoBase):
    def test_registro_crea_usuario_e_inicia_sesion(self):
        res = self.client.post(reverse('onlinecourse:registration'), {
            'username': 'luis', 'psw': 'Clave#123', 'firstname': 'Luis', 'lastname': 'P'})
        self.assertEqual(res.status_code, 302)
        self.assertTrue(User.objects.filter(username='luis').exists())

    def test_registro_con_usuario_existente_muestra_mensaje(self):
        res = self.client.post(reverse('onlinecourse:registration'), {
            'username': 'ana', 'psw': 'x', 'firstname': 'A', 'lastname': 'B'})
        self.assertContains(res, 'User already exists')

    def test_login_incorrecto_muestra_mensaje(self):
        res = self.client.post(reverse('onlinecourse:login'),
                               {'username': 'ana', 'psw': 'mala'})
        self.assertContains(res, 'Invalid username or password')
