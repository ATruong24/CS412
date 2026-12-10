'''
Description: Forms for the mini_insta application
Author: Anthony Truong
Date: Fall 2026
'''

from django import forms
from .models import Review, Profile, Course, Professor, Offering, GradeComponent
# choices for the 1-5 rating drop-downs
RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]


class ReviewForm(forms.ModelForm):
    '''Create or update a Review; the offering and student are set by the view.'''

    class Meta:
        model = Review
        fields = ['overall_rating', 'difficulty', 'hours_per_week',
                  'grade_received', 'would_take_again', 'text']
        labels = {
            'overall_rating': 'Overall rating (1-5)',
            'difficulty': 'Difficulty (1-5)',
            'hours_per_week': 'Hours per week',
            'grade_received': 'Grade received (optional)',
            'would_take_again': 'Would take again',
            'text': 'Your review',
        }
        widgets = {
            'overall_rating': forms.Select(choices=RATING_CHOICES),
            'difficulty': forms.Select(choices=RATING_CHOICES),
            'text': forms.Textarea(attrs={'rows': 5}),
        }

class ProfileForm(forms.ModelForm):
    '''Collect the student profile details during sign up'''

    class Meta:
        model = Profile
        fields = ['display_name', 'major', 'graduation_year']
        labels = {
            'display_name': 'Display name (shown on your reviews)',
            'major': 'Major (optional)',
            'graduation_year': 'Graduation year (optional)',
        }

class CourseForm(forms.ModelForm):
    '''Add a new course to the catalog.'''

    class Meta:
        model = Course
        fields = ['department', 'number', 'title', 'description', 'credits']
        labels = {
            'department': 'Department (e.g. CS)',
            'number': 'Course number (e.g. 412)',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_department(self):
        '''Store departments in capitals, so "cs" and "CS" are the same department.'''
        return self.cleaned_data['department'].strip().upper()


class ProfessorForm(forms.ModelForm):
    '''Add a new professor.'''

    class Meta:
        model = Professor
        fields = ['first_name', 'last_name', 'department']

    def clean_department(self):
        '''Store departments in capitals.'''
        return self.cleaned_data['department'].strip().upper()


class OfferingForm(forms.ModelForm):
    '''Add a new offering of a course; the course is set by the view.'''

    class Meta:
        model = Offering
        fields = ['professor', 'semester', 'year']


class GradeComponentForm(forms.ModelForm):
    '''Add one part of an offering's grading breakdown; offering and submitter are set by the view.'''

    class Meta:
        model = GradeComponent
        fields = ['name', 'weight']
        labels = {
            'name': 'Component (e.g. Midterm)',
            'weight': 'Weight (%)',
        }