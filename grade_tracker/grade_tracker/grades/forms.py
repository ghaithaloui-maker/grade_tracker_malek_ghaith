from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Subject, Grade


class SubjectForm(forms.ModelForm):
    COLOR_CHOICES = [
        ('#00ff88', 'Vert Néon'),
        ('#00d4ff', 'Cyan'),
        ('#ff6b35', 'Orange'),
        ('#ff3366', 'Rose'),
        ('#a855f7', 'Violet'),
        ('#fbbf24', 'Ambre'),
        ('#34d399', 'Émeraude'),
        ('#60a5fa', 'Bleu'),
    ]

    color = forms.ChoiceField(choices=COLOR_CHOICES, widget=forms.RadioSelect(attrs={'class': 'color-radio'}))

    class Meta:
        model = Subject
        fields = ['name', 'code', 'coefficient', 'semester', 'professor', 'color']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control gt-input',
                'placeholder': 'Ex: Mathématiques Avancées'
            }),
            'code': forms.TextInput(attrs={
                'class': 'form-control gt-input',
                'placeholder': 'Ex: MATH301'
            }),
            'coefficient': forms.NumberInput(attrs={
                'class': 'form-control gt-input',
                'step': '0.5', 'min': '0.5', 'max': '10'
            }),
            'semester': forms.Select(attrs={'class': 'form-select gt-input'}),
            'professor': forms.TextInput(attrs={
                'class': 'form-control gt-input',
                'placeholder': 'Ex: Dr. Ben Ahmed'
            }),
        }


class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ['subject', 'exam_type', 'label', 'value', 'weight', 'date', 'notes']
        widgets = {
            'subject': forms.Select(attrs={'class': 'form-select gt-input'}),
            'exam_type': forms.Select(attrs={'class': 'form-select gt-input'}),
            'label': forms.TextInput(attrs={
                'class': 'form-control gt-input',
                'placeholder': 'Ex: DS1 - Chapitre 2'
            }),
            'value': forms.NumberInput(attrs={
                'class': 'form-control gt-input',
                'step': '0.25', 'min': '0', 'max': '20',
                'placeholder': '0 - 20'
            }),
            'weight': forms.NumberInput(attrs={
                'class': 'form-control gt-input',
                'step': '0.5', 'min': '0.5', 'max': '10'
            }),
            'date': forms.DateInput(attrs={
                'class': 'form-control gt-input',
                'type': 'date'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control gt-input',
                'rows': 3,
                'placeholder': 'Remarques optionnelles...'
            }),
        }

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['subject'].queryset = Subject.objects.filter(user=user)


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control gt-input',
        'placeholder': 'votre@email.com'
    }))
    first_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control gt-input',
        'placeholder': 'Prénom'
    }))
    last_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control gt-input',
        'placeholder': 'Nom'
    }))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control gt-input',
                'placeholder': 'Nom d\'utilisateur'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control gt-input', 'placeholder': 'Mot de passe'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control gt-input', 'placeholder': 'Confirmer le mot de passe'})
