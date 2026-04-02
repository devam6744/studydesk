# studyflow/models.py
# --------------------
# Model = ek Python class jo database table represent karti hai.
# Har class = ek table
# Har class variable = ek column

from django.db import models
from django.contrib.auth.models import User


# ─────────────────────────────────────────────
# SUBJECT MODEL
# ─────────────────────────────────────────────
class Subject(models.Model):
    """
    Ek subject jaise Physics, Maths, History.
    Har subject ek specific user ka hota hai.
    """

    # ForeignKey matlab: "har Subject ek User se belong karta hai"
    # on_delete=CASCADE matlab: agar User delete ho to uske saare Subjects bhi delete ho jayein
    # related_name='subjects' matlab: user.subjects.all() se sab subjects mil jayenge
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='subjects'
    )

    # CharField = short text (max 200 characters)
    name = models.CharField(max_length=200)

    # TextField = lamba text, blank=True matlab optional hai
    description = models.TextField(blank=True)

    # auto_now_add=True matlab: jab record create ho tab automatically current time save ho
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Database mein records ko created_at ke hisaab se sort karo (newest first)
        ordering = ['-created_at']

    def __str__(self):
        # Admin panel aur shell mein yahi naam dikhega
        return self.name

    def get_progress(self):
        """
        Is subject ke kitne % units complete hain.
        Ye ek helper method hai jo template mein call kar sakte hain.
        """
        total = self.units.count()
        if total == 0:
            return 0
        completed = self.units.filter(status='completed').count()
        # Integer division ke liye int() use karte hain
        return int((completed / total) * 100)


# ─────────────────────────────────────────────
# UNIT MODEL
# ─────────────────────────────────────────────
class Unit(models.Model):
    """
    Ek chapter/unit jo kisi Subject ke andar hota hai.
    Jaise Physics → Chapter 1: Motion, Chapter 2: Force
    """

    # STATUS CHOICES
    # Ye ek tuple of tuples hai.
    # Pehla value → database mein store hoga
    # Doosra value → user ko dikhayega
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed',   'Completed'),
    ]

    # ForeignKey → har Unit ek Subject se linked hai
    # related_name='units' matlab: subject.units.all() se sab units milenge
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='units'
    )

    name = models.CharField(max_length=200)

    # Notes field — optional, lamba text
    notes = models.TextField(blank=True)

    # Status field with choices
    # default='not_started' → naya unit banane par automatically ye value set hogi
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='not_started'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']  # oldest first (chapter order maintain ho)

    def __str__(self):
        return f"{self.subject.name} → {self.name}"

    def get_status_display_class(self):
        """
        CSS class return karta hai status ke hisaab se.
        Template mein badge color ke liye use hoga.
        """
        mapping = {
            'not_started': 'badge-not-started',
            'in_progress': 'badge-in-progress',
            'completed':   'badge-completed',
        }
        return mapping.get(self.status, 'badge-not-started')
