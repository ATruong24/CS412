'''
Description: Forms for the mini_insta application
Author: Anthony Truong
Date: Fall 2026
'''

from django import forms
from .models import Review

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