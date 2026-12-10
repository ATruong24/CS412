'''
Description: Data model for a course review site that tracks each course's full history
Author: Anthony Truong
Date: Fall 2026
'''

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Profile(models.Model):
    '''A student who uses the site'''

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')    
    display_name = models.CharField(max_length=100)
    major = models.CharField(max_length=100, blank=True)
    graduation_year = models.IntegerField(null=True, blank=True)
    join_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        '''Return a string representation of user profile'''
        return f'{self.display_name} ({self.user.username})'


class Course(models.Model):
    '''A course in the catalog, e.g CS 412, independent of who teaches it.'''

    department = models.CharField(max_length=10)  
    number = models.CharField(max_length=10)            
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    credits = models.IntegerField(default=4)

    class Meta:
        ordering = ['department', 'number']
        unique_together = ['department', 'number']

    def __str__(self):
        '''Return a string representation of the course '''
        return f'{self.department} {self.number}: {self.title}'


class Professor(models.Model):
    '''A professor who has taught one or more courses'''

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    department = models.CharField(max_length=10)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        '''Return a string representation of the professor'''
        return f'{self.first_name} {self.last_name} ({self.department})'


class Offering(models.Model):
    '''One time a Course was taught. Includes specific professor in a specific semester'''

    SEMESTER_CHOICES = [
        ('Spring', 'Spring'),
        ('Summer', 'Summer'),
        ('Fall', 'Fall'),
    ]

    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    professor = models.ForeignKey(Professor, on_delete=models.CASCADE)
    semester = models.CharField(max_length=10, choices=SEMESTER_CHOICES)
    year = models.IntegerField()

    class Meta:
        ordering = ['-year', 'course']
        unique_together = ['course', 'professor', 'semester', 'year']

    def __str__(self):
        '''Return a string representation of the course offering'''
        return (f'{self.course.department} {self.course.number} - '
                f'{self.semester} {self.year} ({self.professor.last_name})')


class Review(models.Model):
    '''One student review of class'''

    offering = models.ForeignKey(Offering, on_delete=models.CASCADE)
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)

    overall_rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    difficulty = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    hours_per_week = models.IntegerField(validators=[MinValueValidator(0)])
    grade_received = models.CharField(max_length=2, blank=True)
    would_take_again = models.BooleanField(default=True)
    text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        unique_together = ['offering', 'profile']   

    def __str__(self):
        '''Return a string representation of the review'''
        return f'{self.profile.display_name} on {self.offering}: {self.overall_rating}/5'


class GradeComponent(models.Model):
    '''One weighted part of a course grading breakdown.'''

    offering = models.ForeignKey(Offering, on_delete=models.CASCADE)
    submitted_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=100)
    weight = models.DecimalField(
        max_digits=5, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)])

    def __str__(self):
        '''Return a string representation of the GradeComponent.'''
        return f'{self.offering}: {self.name} ({self.weight}%)'