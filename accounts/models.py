# studyflow/models.py

from django.db import models
from django.contrib.auth.models import User


# ─────────────────────────────────────────────
# SUBJECT MODEL
# ─────────────────────────────────────────────
class Subject(models.Model):
    user        = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subjects')
    name        = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def get_progress(self):
        total = self.units.count()
        if total == 0:
            return 0
        completed = self.units.filter(status='completed').count()
        return int((completed / total) * 100)


# ─────────────────────────────────────────────
# UNIT MODEL
# ─────────────────────────────────────────────
class Unit(models.Model):
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed',   'Completed'),
    ]

    subject    = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='units')
    name       = models.CharField(max_length=200)
    notes      = models.TextField(blank=True)
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.subject.name} → {self.name}"

    def get_status_display_class(self):
        mapping = {
            'not_started': 'badge-not-started',
            'in_progress': 'badge-in-progress',
            'completed':   'badge-completed',
        }
        return mapping.get(self.status, 'badge-not-started')


# ─────────────────────────────────────────────
# QUESTION MODEL  ← NEW
# ─────────────────────────────────────────────
class Question(models.Model):
    """
    Ek important question jo user save karta hai.

    Real life example:
    - User Physics padh raha hai
    - Chapter 2: Force unit mein ek important question hai
    - User us question ko save karta hai yahan
    - Baad mein filter karke dekh sakta hai:
        "Physics ke saare questions dikhao"
        ya
        "Chapter 2 ke saare questions dikhao"
    """

    # Ye question kis user ka hai
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='questions'
    )

    # Ye question kis unit se linked hai
    # Note: unit ke through subject bhi mil jaata hai
    # jaise question.unit.subject.name → "Physics"
    unit = models.ForeignKey(
        Unit,
        on_delete=models.CASCADE,
        related_name='questions'
    )

    # Question ka text — lamba ho sakta hai isliye TextField
    text = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.text[:60]
