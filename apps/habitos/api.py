from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from .models import Habito


# ---------- API para la app móvil (v1) ----------
# Por ahora es solo de lectura y usa la misma sesión de Django que la web.
# Más adelante se cambia a login con token (ver README, próximos pasos).


def _serializar(h):
    # pasa un hábito a diccionario para poder devolverlo como JSON
    return {
        "id": h.id,
        "nombre": h.nombre,
        "categoria": h.categoria.nombre if h.categoria else None,
        "frecuencia": h.frecuencia,
        "meta_diaria": h.meta_diaria,
        "unidad": h.unidad,
        "hora_recordatorio": h.hora_recordatorio.strftime("%H:%M") if h.hora_recordatorio else None,
        "activo": h.activo,
        # la racha y el porcentaje se calculan en el modelo, así web y móvil muestran lo mismo
        "cumplido_hoy": h.cumplido_hoy(),
        "racha": h.racha(),
        "porcentaje_30d": h.porcentaje(),
    }


@login_required
def api_habitos(request):
    # lo usa la vista "Hoy" de la app: solo los hábitos activos del usuario
    habitos = Habito.objects.filter(usuario=request.user, activo=True)
    return JsonResponse({"habitos": [_serializar(h) for h in habitos]})


@login_required
def api_habito(request, pk):
    # lo usa la vista "Detalle"; si el hábito es de otro usuario responde 404
    h = get_object_or_404(Habito, pk=pk, usuario=request.user)
    data = _serializar(h)
    # se agregan los últimos 30 registros para el calendario
    data["registros"] = [{"fecha": r.fecha.isoformat(), "cantidad": r.cantidad}
                         for r in h.registros.all()[:30]]
    return JsonResponse(data)
