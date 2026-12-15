import json
from datetime import timedelta
from functools import wraps

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from .models import Habito, Registro, TokenApi


# ---------- API para la app móvil (/api/v1/) ----------
# En la semana 9 la API era solo de lectura y usaba la sesión de la web.
# Ahora la app híbrida (Capacitor) inicia sesión con un token que se envía en
# la cabecera:  Authorization: Token <clave>
# Las rutas GET siguen aceptando la sesión, así lo de la semana 9 sigue funcionando.

# el mockup tiene "Unidad de repetición: Día / Semana" y el modelo usa frecuencia
REPETICIONES = {'dia': 'diaria', 'semana': 'semanal'}
LETRAS_DIAS = ['L', 'M', 'X', 'J', 'V', 'S', 'D']  # igual que la tira de días del mockup


def _error(mensaje, estado=400, **extra):
    return JsonResponse({'error': mensaje, **extra}, status=estado)


def _datos(request):
    # la app envía JSON; si viene vacío o mal escrito se usa un diccionario vacío
    try:
        return json.loads(request.body or '{}')
    except ValueError:
        return {}


def _usuario_por_token(request):
    cabecera = request.headers.get('Authorization', '')
    if cabecera.startswith('Token '):
        token = (
            TokenApi.objects.filter(clave=cabecera[6:].strip())
            .select_related('usuario')
            .first()
        )
        if token and token.usuario.is_active:
            return token.usuario
    return None


def api_login(vista):
    # Deja pasar si viene un token válido. La sesión de la web solo se acepta
    # en GET: así un POST/PUT/DELETE no puede venir de otra página usando la
    # cookie del usuario y por eso se puede quitar la protección CSRF.
    @csrf_exempt
    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        usuario = _usuario_por_token(request)
        if usuario is None and request.method == 'GET' and request.user.is_authenticated:
            usuario = request.user
        if usuario is None:
            return _error('Debes iniciar sesión.', 401)
        request.user = usuario
        return vista(request, *args, **kwargs)
    return envoltura


def _serializar_habito(habito):
    return {
        'id': habito.id,
        'nombre': habito.nombre,
        'descripcion': habito.descripcion,
        'categoria': habito.categoria.nombre if habito.categoria else None,
        'frecuencia': habito.frecuencia,
        'meta': habito.meta,
        'unidad': habito.unidad,
        'hora_recordatorio': (
            habito.hora_recordatorio.strftime('%H:%M')
            if habito.hora_recordatorio
            else None
        ),
        'activo': habito.activo,
        'cumplido_hoy': habito.cumplido_hoy(),
        'racha': habito.racha_actual(),
        'porcentaje_30d': habito.porcentaje_30d(),
        'porcentaje_semanal': habito.porcentaje_semanal(),
    }


# ---------- cuentas (pantallas "Iniciar sesión" y "Crear cuenta") ----------

@csrf_exempt
def api_token(request):
    # inicio de sesión desde el teléfono: recibe usuario y clave, devuelve el token
    if request.method != 'POST':
        return _error('Usa POST.', 405)
    d = _datos(request)
    usuario = authenticate(username=d.get('usuario', ''), password=d.get('clave', ''))
    if usuario is None:
        return _error('Usuario o contraseña incorrectos.')
    return JsonResponse({'token': TokenApi.para(usuario).clave, 'usuario': usuario.username})


def _sugerir_nombre(nombre):
    # pantalla "Usuario duplicado": "Prueba con lucia.m24 o elige otro nombre."
    for n in range(24, 100):
        opcion = f'{nombre}{n}'
        if not User.objects.filter(username__iexact=opcion).exists():
            return opcion
    return None


@csrf_exempt
def api_registrarse(request):
    if request.method != 'POST':
        return _error('Usa POST.', 405)
    d = _datos(request)
    nombre = (d.get('usuario') or '').strip()
    correo = (d.get('correo') or '').strip()
    clave = d.get('clave') or ''
    errores = {}
    if not nombre:
        errores['usuario'] = 'Escribe un nombre de usuario.'
    elif User.objects.filter(username__iexact=nombre).exists():
        errores['usuario'] = 'Este nombre de usuario ya está en uso.'
    if not clave:
        errores['clave'] = 'Escribe una contraseña.'
    else:
        try:
            # mismas reglas que la web (mínimo 8 caracteres, no muy común, etc.)
            validate_password(clave, User(username=nombre, email=correo))
        except ValidationError as e:
            errores['clave'] = ' '.join(e.messages)
    if errores:
        extra = {'errores': errores}
        if errores.get('usuario', '').endswith('en uso.'):
            extra['sugerencia'] = _sugerir_nombre(nombre)
        return _error('Revisa los datos.', **extra)
    usuario = User.objects.create_user(username=nombre, email=correo, password=clave)
    return JsonResponse(
        {'token': TokenApi.para(usuario).clave, 'usuario': usuario.username},
        status=201,
    )


@api_login
def api_salir(request):
    # cerrar sesión: se borra el token y el teléfono ya no puede usarlo
    if request.method != 'POST':
        return _error('Usa POST.', 405)
    TokenApi.objects.filter(usuario=request.user).delete()
    return JsonResponse({'ok': True})


# ---------- hábitos (pantallas "Mis hábitos" y "Nuevo hábito") ----------

def _guardar_habito(habito, d):
    # campos del formulario "Nuevo hábito" del mockup:
    # nombre, descripción y repetición (cada N + Día/Semana)
    nombre = (d.get('nombre') or '').strip()
    if not nombre:
        return 'Escribe el nombre del hábito.'
    try:
        cada = int(d.get('cada') or 1)
        if cada < 1:
            raise ValueError
    except (TypeError, ValueError):
        return 'La repetición debe ser un número mayor a 0.'
    repeticion = d.get('repeticion') or 'dia'
    if repeticion not in REPETICIONES:
        return 'La unidad de repetición debe ser día o semana.'
    habito.nombre = nombre[:150]
    habito.descripcion = (d.get('descripcion') or '').strip()[:256]
    habito.meta = cada
    habito.frecuencia = REPETICIONES[repeticion]
    habito.save()
    return None


@api_login
def api_habitos(request):
    if request.method == 'POST':
        habito = Habito(usuario=request.user)
        error = _guardar_habito(habito, _datos(request))
        if error:
            return _error(error)
        return JsonResponse(_serializar_habito(habito), status=201)
    # en la app se muestran en el orden en que se crearon (los nuevos quedan al final)
    habitos = Habito.objects.filter(
        usuario=request.user,
        activo=True,
    ).select_related('categoria').order_by('creado', 'id')
    return JsonResponse({'habitos': [_serializar_habito(h) for h in habitos]})


@api_login
def api_habito_detalle(request, pk):
    # GET ver, PUT editar (lápiz del mockup) y DELETE borrar (basurero del mockup)
    habito = get_object_or_404(Habito, pk=pk, usuario=request.user)
    if request.method == 'PUT':
        error = _guardar_habito(habito, _datos(request))
        if error:
            return _error(error)
        return JsonResponse(_serializar_habito(habito))
    if request.method == 'DELETE':
        habito.delete()
        return JsonResponse({'ok': True})
    data = _serializar_habito(habito)
    data['registros'] = [
        {
            'fecha': r.fecha.isoformat(),
            'cantidad': r.cantidad,
            'nota': r.nota,
        }
        for r in habito.registros.all()[:30]
    ]
    return JsonResponse(data)


@api_login
def api_registrar(request, pk):
    # tocar el círculo: marca o desmarca el día (misma lógica que la web)
    if request.method != 'POST':
        return _error('Usa POST.', 405)
    habito = get_object_or_404(Habito, pk=pk, usuario=request.user)
    hoy = timezone.localdate()
    registro = Registro.objects.filter(habito=habito, fecha=hoy).first()
    if registro:
        registro.delete()
    else:
        Registro.objects.create(habito=habito, fecha=hoy, cantidad=habito.meta)
    return JsonResponse(_serializar_habito(habito))


@api_login
def api_resumen(request):
    # tarjeta "Tu progreso de hoy" y tira de días de la semana (L a D)
    habitos = Habito.objects.filter(usuario=request.user, activo=True)
    total = habitos.count()
    hoy = timezone.localdate()
    completados = Registro.objects.filter(habito__in=habitos, fecha=hoy).count()
    lunes = hoy - timedelta(days=hoy.weekday())
    dias_con_registro = set(
        Registro.objects.filter(
            habito__usuario=request.user,
            fecha__gte=lunes,
            fecha__lte=lunes + timedelta(days=6),
        ).values_list('fecha', flat=True)
    )
    semana = []
    for i in range(7):
        dia = lunes + timedelta(days=i)
        semana.append({
            'fecha': dia.isoformat(),
            'letra': LETRAS_DIAS[i],
            'numero': dia.day,
            'hoy': dia == hoy,
            'con_registros': dia in dias_con_registro,
        })
    return JsonResponse({
        'usuario': request.user.first_name or request.user.username,
        'completados': completados,
        'total': total,
        'porcentaje': round(100 * completados / total) if total else 0,
        'semana': semana,
    })
