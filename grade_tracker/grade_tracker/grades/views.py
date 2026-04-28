from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.db.models import Q, Avg
from .models import Subject, Grade
from .forms import SubjectForm, GradeForm, CustomUserCreationForm


# ─────────────────────────────────────────────
# Public Views
# ─────────────────────────────────────────────

def home(request):
    """Landing page."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'grades/home.html')


def register(request):
    """User registration."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.save()
            login(request, user)
            messages.success(request, f'Bienvenue {user.first_name} ! Votre compte a été créé.')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'grades/register.html', {'form': form})


# ─────────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────────

@login_required
def dashboard(request):
    """Main dashboard with stats and overview."""
    subjects = Subject.objects.filter(user=request.user)
    recent_grades = Grade.objects.filter(subject__user=request.user).order_by('-date')[:5]

    # Compute overall average
    all_averages = []
    weighted_sum = 0
    total_coeff = 0
    for subj in subjects:
        avg = subj.get_average()
        if avg is not None:
            weighted_sum += avg * subj.coefficient
            total_coeff += subj.coefficient
            all_averages.append(avg)

    overall_avg = round(weighted_sum / total_coeff, 2) if total_coeff > 0 else None

    # Counts
    passing = sum(1 for s in subjects if s.get_status() == 'pass')
    failing = sum(1 for s in subjects if s.get_status() == 'fail')
    total_grades = Grade.objects.filter(subject__user=request.user).count()

    context = {
        'subjects': subjects,
        'recent_grades': recent_grades,
        'overall_avg': overall_avg,
        'total_subjects': subjects.count(),
        'total_grades': total_grades,
        'passing': passing,
        'failing': failing,
    }
    return render(request, 'grades/dashboard.html', context)


# ─────────────────────────────────────────────
# Subject CRUD
# ─────────────────────────────────────────────

@login_required
def subject_list(request):
    """List all subjects with search."""
    query = request.GET.get('q', '')
    semester = request.GET.get('semester', '')
    subjects = Subject.objects.filter(user=request.user)
    if query:
        subjects = subjects.filter(Q(name__icontains=query) | Q(code__icontains=query) | Q(professor__icontains=query))
    if semester:
        subjects = subjects.filter(semester=semester)
    return render(request, 'grades/subject_list.html', {
        'subjects': subjects,
        'query': query,
        'semester': semester,
    })


@login_required
def subject_create(request):
    """Create a new subject."""
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            subject = form.save(commit=False)
            subject.user = request.user
            subject.save()
            messages.success(request, f'Matière « {subject.name} » ajoutée avec succès !')
            return redirect('subject_list')
    else:
        form = SubjectForm()
    return render(request, 'grades/subject_form.html', {'form': form, 'action': 'Ajouter'})


@login_required
def subject_detail(request, pk):
    """View subject detail with all grades."""
    subject = get_object_or_404(Subject, pk=pk, user=request.user)
    grades = subject.grades.all()
    query = request.GET.get('q', '')
    if query:
        grades = grades.filter(Q(label__icontains=query) | Q(exam_type__icontains=query))
    return render(request, 'grades/subject_detail.html', {
        'subject': subject,
        'grades': grades,
        'query': query,
    })


@login_required
def subject_update(request, pk):
    """Update an existing subject."""
    subject = get_object_or_404(Subject, pk=pk, user=request.user)
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, f'Matière « {subject.name} » mise à jour !')
            return redirect('subject_list')
    else:
        form = SubjectForm(instance=subject)
    return render(request, 'grades/subject_form.html', {'form': form, 'action': 'Modifier', 'subject': subject})


@login_required
def subject_delete(request, pk):
    """Delete a subject."""
    subject = get_object_or_404(Subject, pk=pk, user=request.user)
    if request.method == 'POST':
        name = subject.name
        subject.delete()
        messages.success(request, f'Matière « {name} » supprimée.')
        return redirect('subject_list')
    return render(request, 'grades/subject_confirm_delete.html', {'subject': subject})


# ─────────────────────────────────────────────
# Grade CRUD
# ─────────────────────────────────────────────

@login_required
def grade_list(request):
    """List all grades with search."""
    query = request.GET.get('q', '')
    exam_type = request.GET.get('type', '')
    grades = Grade.objects.filter(subject__user=request.user)
    if query:
        grades = grades.filter(
            Q(label__icontains=query) |
            Q(subject__name__icontains=query) |
            Q(notes__icontains=query)
        )
    if exam_type:
        grades = grades.filter(exam_type=exam_type)
    return render(request, 'grades/grade_list.html', {
        'grades': grades,
        'query': query,
        'exam_type': exam_type,
        'exam_types': Grade.EXAM_TYPE_CHOICES,
    })


@login_required
def grade_create(request, subject_pk=None):
    """Create a new grade."""
    initial = {}
    if subject_pk:
        subject = get_object_or_404(Subject, pk=subject_pk, user=request.user)
        initial['subject'] = subject
    if request.method == 'POST':
        form = GradeForm(user=request.user, data=request.POST)
        if form.is_valid():
            grade = form.save()
            messages.success(request, f'Note {grade.value}/20 ajoutée pour « {grade.subject.name} » !')
            if subject_pk:
                return redirect('subject_detail', pk=subject_pk)
            return redirect('grade_list')
    else:
        form = GradeForm(user=request.user, initial=initial)
    return render(request, 'grades/grade_form.html', {'form': form, 'action': 'Ajouter'})


@login_required
def grade_update(request, pk):
    """Update a grade."""
    grade = get_object_or_404(Grade, pk=pk, subject__user=request.user)
    if request.method == 'POST':
        form = GradeForm(user=request.user, data=request.POST, instance=grade)
        if form.is_valid():
            form.save()
            messages.success(request, 'Note mise à jour avec succès !')
            return redirect('subject_detail', pk=grade.subject.pk)
    else:
        form = GradeForm(user=request.user, instance=grade)
    return render(request, 'grades/grade_form.html', {'form': form, 'action': 'Modifier', 'grade': grade})


@login_required
def grade_delete(request, pk):
    """Delete a grade."""
    grade = get_object_or_404(Grade, pk=pk, subject__user=request.user)
    subject_pk = grade.subject.pk
    if request.method == 'POST':
        grade.delete()
        messages.success(request, 'Note supprimée.')
        return redirect('subject_detail', pk=subject_pk)
    return render(request, 'grades/grade_confirm_delete.html', {'grade': grade})
