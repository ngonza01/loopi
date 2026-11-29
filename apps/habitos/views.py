from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import FormularioCategoria, FormularioHabito, FormularioLogin
from .models import Categoria, Habito, Registro


# ---------- Cuentas de usuario ----------

def iniciar_sesion(request):
    form = FormularioLogin(request.POST or None)
    contexto = {'mensaje': None, 'form': form, 'boton': 'Entrar'}
    if request.POST and form.is_valid():
        usuario = authenticate(**form.cleaned_data)
        if usuario is not None:
            login(request, usuario)
            return redirect('habitos:lista-habitos')
        contexto['mensaje'] = 'Usuario o contraseña incorrecta'
    return render(request, 'habitos/iniciar_sesion.html', contexto)


def registrarse(request):
    form = UserCreationForm(request.POST or None)
    if request.POST and form.is_valid():
        usuario = form.save()
        login(request, usuario)
        messages.success(request, 'Cuenta creada correctamente.')
        return redirect('habitos:lista-habitos')
    return render(request, 'habitos/registro_usuario.html', {'form': form, 'boton': 'Crear cuenta'})


@login_required
def cerrar_sesion(request):
    logout(request)
    return redirect('habitos:iniciar-sesion')


# ---------- CRUD de hábitos ----------

@login_required
def lista_habitos(request):
    habitos = Habito.objects.filter(usuario=request.user).select_related('categoria')
    return render(request, 'habitos/lista_habitos.html', {'habitos': habitos})


@login_required
def detalle_habito(request, pk):
    habito = get_object_or_404(Habito, pk=pk, usuario=request.user)
    registros = habito.registros.all()[:10]
    return render(
        request,
        'habitos/detalle_habito.html',
        {'habito': habito, 'registros': registros},
    )


@login_required
def crear_habito(request):
    form = FormularioHabito(request.POST or None, usuario=request.user)
    if request.POST and form.is_valid():
        habito = form.save(commit=False)
        habito.usuario = request.user
        habito.save()
        messages.success(request, 'Hábito creado correctamente.')
        return redirect('habitos:lista-habitos')
    return render(
        request,
        'habitos/formulario_habito.html',
        {'form': form, 'titulo': 'Nuevo hábito', 'boton': 'Guardar'},
    )


@login_required
def editar_habito(request, pk):
    habito = get_object_or_404(Habito, pk=pk, usuario=request.user)
    form = FormularioHabito(request.POST or None, instance=habito, usuario=request.user)
    if request.POST and form.is_valid():
        form.save()
        messages.success(request, 'Hábito actualizado.')
        return redirect('habitos:lista-habitos')
    return render(
        request,
        'habitos/formulario_habito.html',
        {'form': form, 'titulo': 'Editar hábito', 'boton': 'Guardar cambios'},
    )


@login_required
def eliminar_habito(request, pk):
    habito = get_object_or_404(Habito, pk=pk, usuario=request.user)
    if request.method == 'POST':
        habito.delete()
        messages.success(request, 'Hábito eliminado.')
        return redirect('habitos:lista-habitos')
    return render(request, 'habitos/confirmar_eliminar.html', {'habito': habito})


@login_required
@require_POST
def registrar_habito(request, pk):
    habito = get_object_or_404(Habito, pk=pk, usuario=request.user)
    hoy = timezone.localdate()
    registro = Registro.objects.filter(habito=habito, fecha=hoy).first()
    if registro:
        registro.delete()
        messages.info(request, 'Registro de hoy eliminado.')
    else:
        Registro.objects.create(habito=habito, fecha=hoy, cantidad=habito.meta)
        messages.success(request, 'Hábito marcado como cumplido hoy.')
    return redirect(request.POST.get('next') or 'habitos:lista-habitos')


# ---------- CRUD de categorías (por usuario) ----------

@login_required
def lista_categorias(request):
    categorias = Categoria.objects.filter(usuario=request.user)
    return render(request, 'habitos/categorias/lista_categorias.html', {'categorias': categorias})


@login_required
def crear_categoria(request):
    form = FormularioCategoria(request.POST or None)
    if request.POST and form.is_valid():
        categoria = form.save(commit=False)
        categoria.usuario = request.user
        categoria.save()
        messages.success(request, 'Categoría creada.')
        return redirect('habitos:lista-categorias')
    return render(
        request,
        'habitos/categorias/formulario_categoria.html',
        {'form': form, 'titulo': 'Nueva categoría', 'boton': 'Guardar'},
    )


@login_required
def editar_categoria(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk, usuario=request.user)
    form = FormularioCategoria(request.POST or None, instance=categoria)
    if request.POST and form.is_valid():
        form.save()
        messages.success(request, 'Categoría actualizada.')
        return redirect('habitos:lista-categorias')
    return render(
        request,
        'habitos/categorias/formulario_categoria.html',
        {'form': form, 'titulo': 'Editar categoría', 'boton': 'Guardar cambios'},
    )


@login_required
def eliminar_categoria(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk, usuario=request.user)
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, 'Categoría eliminada.')
        return redirect('habitos:lista-categorias')
    return render(
        request,
        'habitos/categorias/confirmar_eliminar_categoria.html',
        {'categoria': categoria},
    )