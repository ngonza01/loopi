from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from .models import Habito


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
    }


@login_required
def api_habitos(request):
    habitos = Habito.objects.filter(
        usuario=request.user,
        activo=True,
    ).select_related('categoria')
    return JsonResponse({'habitos': [_serializar_habito(h) for h in habitos]})


@login_required
def api_habito_detalle(request, pk):
    habito = get_object_or_404(Habito, pk=pk, usuario=request.user)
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