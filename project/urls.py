'''
Description: URL files to paths for projects
Author: Anthony Truong
Date: Fall 2026
'''

from django.urls import path
from django.contrib.auth import views as auth_views
from .views import (CourseListView, CourseDetailView, ProfessorListView, ProfessorDetailView,
                    OfferingDetailView, CreateReviewView, UpdateReviewView, DeleteReviewView,
                    grade_calculator, SignUpView, CreateCourseView, CreateProfessorView,
                    CreateOfferingView, CreateGradeComponentView)

urlpatterns = [
    path('', CourseListView.as_view(), name='course_list'),
    path('course/<int:pk>', CourseDetailView.as_view(), name='course_detail'),
    path('professors', ProfessorListView.as_view(), name='professor_list'),
    path('professor/<int:pk>', ProfessorDetailView.as_view(), name='professor_detail'),
    path('offering/<int:pk>', OfferingDetailView.as_view(), name='offering_detail'),
    path('offering/<int:pk>/calculator', grade_calculator, name='grade_calculator'),
    path('signup/', SignUpView.as_view(), name='project_signup'),
    path('course/add', CreateCourseView.as_view(), name='create_course'),
    path('professor/add', CreateProfessorView.as_view(), name='create_professor'),
    path('course/<int:pk>/add_offering', CreateOfferingView.as_view(), name='create_offering'),
    path('offering/<int:pk>/add_component', CreateGradeComponentView.as_view(),
         name='create_grade_component'),

    # Reviews
    path('offering/<int:pk>/review', CreateReviewView.as_view(), name='create_review'),
    path('review/<int:pk>/update', UpdateReviewView.as_view(), name='update_review'),
    path('review/<int:pk>/delete', DeleteReviewView.as_view(), name='delete_review'),

    # Login / Logout
    path('login/', auth_views.LoginView.as_view(template_name='project/login.html',
                                                redirect_authenticated_user=True),
         name='project_login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='course_list'),
         name='project_logout'),
]