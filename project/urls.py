'''
Description: URL files to paths for projects
Author: Anthony Truong
Date: Fall 2026
'''

from django.urls import path
from .views import (CourseListView, CourseDetailView, ProfessorListView, ProfessorDetailView, OfferingDetailView)

urlpatterns = [
    path('', CourseListView.as_view(), name='course_list'),
    path('course/<int:pk>', CourseDetailView.as_view(), name='course_detail'),
    path('professors', ProfessorListView.as_view(), name='professor_list'),
    path('professor/<int:pk>', ProfessorDetailView.as_view(), name='professor_detail'),
    path('offering/<int:pk>', OfferingDetailView.as_view(), name='offering_detail'),
]