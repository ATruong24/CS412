'''
Description: Views to show detail for courses, professors and offerings
Author: Anthony Truong
Date: Fall 2026
'''

from django.views.generic import ListView, DetailView
from .models import Course, Professor, Offering

class CourseListView(ListView):
    '''Displays all courses'''

    model = Course
    template_name = 'project/course_list.html'
    context_object_name = 'courses'


class CourseDetailView(DetailView):
    '''Display one course and every time it has been offered'''

    model = Course
    template_name = 'project/course_detail.html'
    context_object_name = 'course'


class ProfessorListView(ListView):
    '''Displays all professors'''

    model = Professor
    template_name = 'project/professor_list.html'
    context_object_name = 'professors'


class ProfessorDetailView(DetailView):
    '''Display one professor and every offering they have taught'''

    model = Professor
    template_name = 'project/professor_detail.html'
    context_object_name = 'professor'


class OfferingDetailView(DetailView):
    '''Display one offering with its reviews and grading breakdown'''

    model = Offering
    template_name = 'project/offering_detail.html'
    context_object_name = 'offering'