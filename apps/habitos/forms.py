from django import forms

from .models import Categoria, Habito


# Formulario para crear y editar hábitos.
# ModelForm arma los campos solo a partir del modelo Habito.
class FormularioHabito(forms.ModelForm):
    class Meta:
        model = Habito
        # el usuario no va aquí porque se asigna en la vista (es el que inició sesión)
        fields = ['nombre', 'descripcion', 'categoria', 'meta', 'unidad', 'fecha_inicio', 'activo']
        widgets = {
                    # para que la hora y la fecha se elijan con el selector del navegador
                    "hora_recordatorio": forms.TimeInput(attrs={"type": "time"}),
                    "fecha_inicio": forms.DateInput(attrs={"type": "date"}),
                }
        
        
# Formulario de categorías (el ejemplo no lo tenía porque solo se listaban)
class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ["nombre", "descripcion"]
        


# Formulario de inicio de sesión (igual que en el ejemplo)
class FormularioLogin(forms.Form):
    username = forms.CharField(label='Usuario')
    password = forms.CharField(widget=forms.PasswordInput, label='Contraseña')
