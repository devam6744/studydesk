# studyflow/urls.py

from django.urls import path
from accounts import views

urlpatterns = [

    # ── AUTH ──────────────────────────────────
    path('',        views.login_view,  name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),

    # ── DASHBOARD ─────────────────────────────
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # ── SUBJECTS ──────────────────────────────
    path('subjects/',                 views.subject_list,   name='subject_list'),
    path('subjects/<int:pk>/',        views.subject_detail, name='subject_detail'),
    path('subjects/<int:pk>/delete/', views.subject_delete, name='subject_delete'),

    # ── UNITS ─────────────────────────────────
    path('units/<int:pk>/',         views.unit_detail,        name='unit_detail'),
    path('units/<int:pk>/delete/',  views.unit_delete,        name='unit_delete'),
    path('units/<int:pk>/status/',  views.unit_update_status, name='unit_update_status'),

    # ── QUESTIONS ─────────────────────────────
    path('questions/',                 views.question_list,   name='question_list'),
    path('questions/<int:pk>/delete/', views.question_delete, name='question_delete'),

    # ── PROGRESS ──────────────────────────────
    path('progress/', views.progress_view, name='progress'),

]
