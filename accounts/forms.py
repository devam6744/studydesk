# studyflow/forms.py

from django import forms
from .models import Subject, Unit, Question


# ─────────────────────────────────────────────
# SUBJECT FORM
# ─────────────────────────────────────────────
class SubjectForm(forms.ModelForm):
    class Meta:
        model  = Subject
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g. Physics, Mathematics',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'Brief description (optional)',
                'rows': 2,
            }),
        }
        labels = {
            'name': 'Subject Name',
            'description': 'Description',
        }


# ─────────────────────────────────────────────
# UNIT FORM
# ─────────────────────────────────────────────
class UnitForm(forms.ModelForm):
    class Meta:
        model  = Unit
        fields = ['name', 'notes', 'status']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g. Chapter 1: Introduction',
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'Add your notes here...',
                'rows': 5,
            }),
            'status': forms.Select(attrs={
                'class': 'form-select',
            }),
        }
        labels = {
            'name'  : 'Unit Name',
            'notes' : 'Notes',
            'status': 'Status',
        }


# ─────────────────────────────────────────────
# QUESTION FORM  ← NEW
# ─────────────────────────────────────────────
class QuestionForm(forms.ModelForm):
    """
    Is form mein 2 fields hain:
    1. unit   → dropdown — kaunse unit ka question hai
    2. text   → question ka text

    IMPORTANT:
    unit dropdown mein sirf logged-in user ke units dikhenge.
    Ye hum view mein set karenge — form ke __init__ method se.
    """

    class Meta:
        model  = Question
        fields = ['unit', 'text']
        widgets = {
            'unit': forms.Select(attrs={
                'class': 'form-select',
            }),
            'text': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'Type your important question here...',
                'rows': 3,
            }),
        }
        labels = {
            'unit': 'Select Unit',
            'text': 'Question',
        }

    def __init__(self, user, *args, **kwargs):
        """
        __init__ = jab form create hota hai tab ye method chalti hai.

        Hum yahan user pass karte hain taaki sirf
        us user ke units dropdown mein dikhen.

        Bina is filter ke, dusre users ke units bhi
        dropdown mein aa jaate — jo bilkul galat hoga!

        Calling pattern in view:
            form = QuestionForm(user=request.user)
        """
        # Pehle parent class ka __init__ chalao (default kaam karo)
        super().__init__(*args, **kwargs)

        # Ab unit dropdown ko filter karo
        # Sirf is user ke subjects ke units dikhao
        self.fields['unit'].queryset = Unit.objects.filter(
            subject__user=user
        )
