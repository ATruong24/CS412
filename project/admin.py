'''
<!--
Description: Registers the models and help migrate
Author: Anthony Truong
Date: Fall 2026
-->
'''


from django.contrib import admin
from .models import Profile, Course, Professor, Offering, Review, GradeComponent

admin.site.register(Profile)
admin.site.register(Course)
admin.site.register(Professor)
admin.site.register(Offering)
admin.site.register(Review)
admin.site.register(GradeComponent)