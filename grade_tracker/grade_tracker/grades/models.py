from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Subject(models.Model):
    """Represents an academic subject/course."""
    SEMESTER_CHOICES = [
        (1, 'Semestre 1'),
        (2, 'Semestre 2'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subjects')
    name = models.CharField(max_length=100, verbose_name="Matière")
    code = models.CharField(max_length=20, verbose_name="Code", blank=True)
    coefficient = models.FloatField(
        default=1.0,
        validators=[MinValueValidator(0.5), MaxValueValidator(10.0)],
        verbose_name="Coefficient"
    )
    semester = models.IntegerField(choices=SEMESTER_CHOICES, default=1, verbose_name="Semestre")
    professor = models.CharField(max_length=100, blank=True, verbose_name="Professeur")
    color = models.CharField(max_length=7, default='#00ff88', verbose_name="Couleur")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['semester', 'name']
        unique_together = ['user', 'code']

    def __str__(self):
        return f"{self.code} - {self.name}" if self.code else self.name

    def get_average(self):
        grades = self.grades.all()
        if not grades:
            return None
        total_weight = sum(g.weight for g in grades)
        if total_weight == 0:
            return None
        weighted_sum = sum(g.value * g.weight for g in grades)
        return round(weighted_sum / total_weight, 2)

    def get_status(self):
        avg = self.get_average()
        if avg is None:
            return 'unknown'
        if avg >= 10:
            return 'pass'
        return 'fail'

    def get_letter_grade(self):
        avg = self.get_average()
        if avg is None:
            return 'N/A'
        if avg >= 16:
            return 'A'
        elif avg >= 14:
            return 'B'
        elif avg >= 12:
            return 'C'
        elif avg >= 10:
            return 'D'
        else:
            return 'F'


class Grade(models.Model):
    """Represents a grade/note for a subject."""
    EXAM_TYPE_CHOICES = [
        ('CC', 'Contrôle Continu'),
        ('DS', 'Devoir Surveillé'),
        ('TP', 'Travaux Pratiques'),
        ('EXAM', 'Examen Final'),
        ('PROJET', 'Projet'),
        ('ORAL', 'Oral'),
        ('AUTRE', 'Autre'),
    ]

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='grades')
    exam_type = models.CharField(max_length=10, choices=EXAM_TYPE_CHOICES, default='CC', verbose_name="Type")
    label = models.CharField(max_length=100, verbose_name="Libellé")
    value = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(20)],
        verbose_name="Note (/20)"
    )
    weight = models.FloatField(
        default=1.0,
        validators=[MinValueValidator(0.1), MaxValueValidator(10.0)],
        verbose_name="Pondération"
    )
    date = models.DateField(verbose_name="Date")
    notes = models.TextField(blank=True, verbose_name="Remarques")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.subject.name} - {self.label}: {self.value}/20"

    def get_percentage(self):
        return round((self.value / 20) * 100, 1)

    def get_color_class(self):
        if self.value >= 16:
            return 'excellent'
        elif self.value >= 14:
            return 'good'
        elif self.value >= 10:
            return 'average'
        else:
            return 'poor'
