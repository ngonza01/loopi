from django import forms

from .models import Categoria, Habito


# Formulario para crear y editar hábitos.
class FormularioHabito(forms.ModelForm):
    class Meta:
        model = Habito
        # el usuario no va aquí porque se asigna en la vista (es el que inició sesión)
        fields = [
            'nombre',
            'descripcion',
            'categoria',
            'frecuencia',
            'meta',
            'unidad',
            'hora_recordatorio',
            'fecha_inicio',
            'activo',
        ]
        widgets = {
            'fecha_inicio': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'hora_recordatorio': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
        }

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        if usuario is not None:
            self.fields['categoria'].queryset = Categoria.objects.filter(usuario=usuario)


# Formulario para crear y editar categorías del usuario
class FormularioCategoria(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion']


# Formulario de inicio de sesión
class FormularioLogin(forms.Form):
    username = forms.CharField(label='Usuario')
    password = forms.CharField(widget=forms.PasswordInput, label='Contraseña')