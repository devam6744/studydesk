# studyflow/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Subject, Unit, Question
from .forms import SubjectForm, UnitForm, QuestionForm


# ─────────────────────────────────────────────
# AUTH VIEWS
# ─────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        if not username or not password:
            messages.error(request, 'Please fill in both fields.')
            return render(request, 'login.html')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
            return render(request, 'login.html')
    return render(request, 'login.html')


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username  = request.POST.get('username', '').strip()
        email     = request.POST.get('email', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        if not username or not password1 or not password2:
            messages.error(request, 'Please fill in all required fields.')
            return render(request, 'signup.html')
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'signup.html')
        if len(password1) < 6:
            messages.error(request, 'Password must be at least 6 characters.')
            return render(request, 'signup.html')
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return render(request, 'signup.html')
        user = User.objects.create_user(
            username=username, email=email, password=password1
        )
        login(request, user)
        messages.success(request, f'Welcome, {user.username}!')
        return redirect('dashboard')
    return render(request, 'signup.html')


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'Logged out successfully.')
    return redirect('login')


# ─────────────────────────────────────────────
# DASHBOARD VIEW
# ─────────────────────────────────────────────
@login_required(login_url='login')
def dashboard_view(request):
    subjects         = Subject.objects.filter(user=request.user)
    total_subjects   = subjects.count()
    total_units      = Unit.objects.filter(subject__user=request.user).count()
    completed_units  = Unit.objects.filter(
        subject__user=request.user, status='completed'
    ).count()
    progress_percent = int((completed_units / total_units) * 100) if total_units > 0 else 0

    context = {
        'total_subjects'  : total_subjects,
        'completed_units' : completed_units,
        'progress_percent': progress_percent,
        'recent_subjects' : subjects[:3],
    }
    return render(request, 'dashboard.html', context)


# ─────────────────────────────────────────────
# SUBJECT VIEWS
# ─────────────────────────────────────────────
@login_required(login_url='login')
def subject_list(request):
    subjects = Subject.objects.filter(user=request.user)
    form     = SubjectForm()
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            subject      = form.save(commit=False)
            subject.user = request.user
            subject.save()
            messages.success(request, f'"{subject.name}" added!')
            return redirect('subject_list')
        else:
            messages.error(request, 'Please fix the errors.')
    return render(request, 'subject_list.html', {'subjects': subjects, 'form': form})


@login_required(login_url='login')
def subject_detail(request, pk):
    subject = get_object_or_404(Subject, pk=pk, user=request.user)
    units   = subject.units.all()
    form    = UnitForm()
    if request.method == 'POST':
        form = UnitForm(request.POST)
        if form.is_valid():
            unit         = form.save(commit=False)
            unit.subject = subject
            unit.save()
            messages.success(request, f'Unit "{unit.name}" added!')
            return redirect('subject_detail', pk=subject.pk)
        else:
            messages.error(request, 'Please fix the errors.')
    context = {
        'subject' : subject,
        'units'   : units,
        'form'    : form,
        'progress': subject.get_progress(),
    }
    return render(request, 'subject_detail.html', context)


@login_required(login_url='login')
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk, user=request.user)
    if request.method == 'POST':
        name = subject.name
        subject.delete()
        messages.success(request, f'"{name}" deleted.')
    return redirect('subject_list')


# ─────────────────────────────────────────────
# UNIT VIEWS
# ─────────────────────────────────────────────
@login_required(login_url='login')
def unit_detail(request, pk):
    unit = get_object_or_404(Unit, pk=pk, subject__user=request.user)
    form = UnitForm(instance=unit)
    if request.method == 'POST':
        form = UnitForm(request.POST, instance=unit)
        if form.is_valid():
            form.save()
            messages.success(request, 'Unit updated!')
            return redirect('unit_detail', pk=unit.pk)
    context = {'unit': unit, 'subject': unit.subject, 'form': form}
    return render(request, 'unit_detail.html', context)


@login_required(login_url='login')
def unit_delete(request, pk):
    unit       = get_object_or_404(Unit, pk=pk, subject__user=request.user)
    subject_pk = unit.subject.pk
    if request.method == 'POST':
        unit.delete()
        messages.success(request, 'Unit deleted.')
    return redirect('subject_detail', pk=subject_pk)


@login_required(login_url='login')
def unit_update_status(request, pk):
    unit = get_object_or_404(Unit, pk=pk, subject__user=request.user)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['not_started', 'in_progress', 'completed']:
            unit.status = new_status
            unit.save()
            messages.success(request, 'Status updated!')
    return redirect('subject_detail', pk=unit.subject.pk)


# ─────────────────────────────────────────────
# QUESTION VIEWS
# ─────────────────────────────────────────────
@login_required(login_url='login')
def question_list(request):
    questions = Question.objects.filter(user=request.user)
    subjects  = Subject.objects.filter(user=request.user)
    units     = Unit.objects.none()

    selected_subject = request.GET.get('subject')
    selected_unit    = request.GET.get('unit')

    if selected_subject:
        questions = questions.filter(unit__subject__id=selected_subject)
        units     = Unit.objects.filter(
            subject__id=selected_subject,
            subject__user=request.user
        )
    if selected_unit:
        questions = questions.filter(unit__id=selected_unit)

    form = QuestionForm(user=request.user)

    if request.method == 'POST':
        form = QuestionForm(user=request.user, data=request.POST)
        if form.is_valid():
            question      = form.save(commit=False)
            question.user = request.user
            question.save()
            messages.success(request, 'Question saved!')
            return redirect('question_list')
        else:
            messages.error(request, 'Please fix the errors.')

    context = {
        'questions'       : questions,
        'subjects'        : subjects,
        'units'           : units,
        'form'            : form,
        'selected_subject': selected_subject,
        'selected_unit'   : selected_unit,
    }
    return render(request, 'question_list.html', context)


@login_required(login_url='login')
def question_delete(request, pk):
    question = get_object_or_404(Question, pk=pk, user=request.user)
    if request.method == 'POST':
        question.delete()
        messages.success(request, 'Question deleted.')
    return redirect('question_list')


# ─────────────────────────────────────────────
# PROGRESS VIEW  ← NEW
# ─────────────────────────────────────────────
@login_required(login_url='login')
def progress_view(request):
    """
    Yahan hum saara progress data calculate karke
    template ko dete hain.

    Koi naya model nahi — sirf existing data
    ko alag alag tarike se calculate karte hain.
    """

    # ── OVERALL STATS ──────────────────────────

    # Saare units is user ke
    total_units = Unit.objects.filter(
        subject__user=request.user
    ).count()

    # Status ke hisaab se count karo
    completed_units   = Unit.objects.filter(
        subject__user=request.user,
        status='completed'
    ).count()

    in_progress_units = Unit.objects.filter(
        subject__user=request.user,
        status='in_progress'
    ).count()

    not_started_units = Unit.objects.filter(
        subject__user=request.user,
        status='not_started'
    ).count()

    # Overall percentage
    overall_percent = int(
        (completed_units / total_units) * 100
    ) if total_units > 0 else 0

    # ── SUBJECT-WISE DATA ──────────────────────
    # Har subject ke liye progress calculate karo
    # Template mein directly subject.get_progress() call kar sakte hain
    # Lekin units count bhi chahiye — isliye yahan prepare karte hain

    subjects = Subject.objects.filter(user=request.user)

    # Har subject ke liye ek dictionary banao
    # jisme uska progress aur unit counts honge
    subjects_data = []
    for subject in subjects:
        total    = subject.units.count()
        done     = subject.units.filter(status='completed').count()
        ongoing  = subject.units.filter(status='in_progress').count()
        pending  = subject.units.filter(status='not_started').count()
        percent  = subject.get_progress()

        # Ye dictionary template mein use hogi
        subjects_data.append({
            'subject' : subject,
            'total'   : total,
            'done'    : done,
            'ongoing' : ongoing,
            'pending' : pending,
            'percent' : percent,
        })

    context = {
        # Overall stats
        'total_units'      : total_units,
        'completed_units'  : completed_units,
        'in_progress_units': in_progress_units,
        'not_started_units': not_started_units,
        'overall_percent'  : overall_percent,
        'total_subjects'   : subjects.count(),
        'total_questions'  : Question.objects.filter(user=request.user).count(),

        # Subject wise data
        'subjects_data'    : subjects_data,
    }
    return render(request, 'progress.html', context)
