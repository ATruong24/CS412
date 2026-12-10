'''
Description: Views to show detail for courses, professors and offerings
Author: Anthony Truong
Date: Fall 2026
'''

from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.db.models import Q, Avg, Count
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
import plotly
import plotly.graph_objs as go

from .models import Course, Professor, Offering, Review, Profile
from .forms import ReviewForm

# order of semesters within a year, for sorting offerings chronologically
SEMESTER_ORDER = {'Spring': 0, 'Summer': 1, 'Fall': 2}


class CourseListView(ListView):
    '''Display all courses, filtered if requested'''

    model = Course
    template_name = 'project/course_list.html'
    context_object_name = 'courses'

    def get_queryset(self):
        '''Return the courses matching the search text and department'''
        courses = super().get_queryset()

        query = self.request.GET.get('q')
        if query:
            for word in query.split():
                courses = courses.filter(
                    Q(department__icontains=word) |
                    Q(number__icontains=word) |
                    Q(title__icontains=word)
                )

        department = self.request.GET.get('department')
        if department:
            courses = courses.filter(department=department)

        return courses

    def get_context_data(self, **kwargs):
        '''Add the department choices and the previous search to the context'''
        context = super().get_context_data(**kwargs)
        context['departments'] = (Course.objects.values_list('department', flat=True)
                                  .distinct().order_by('department'))
        context['selected'] = self.request.GET
        return context

class CourseDetailView(DetailView):
    '''Display one course with a report on its full offering history'''

    model = Course
    template_name = 'project/course_detail.html'
    context_object_name = 'course'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.object

        # Overall averages
        context['summary'] = Review.objects.filter(offering__course=course).aggregate(
            avg_rating=Avg('overall_rating'),
            avg_difficulty=Avg('difficulty'),
            avg_hours=Avg('hours_per_week'),
            num_reviews=Count('id'),
        )

        # Each offering with its averages
        offerings = (Offering.objects.filter(course=course)
                     .select_related('professor')
                     .annotate(avg_rating=Avg('review__overall_rating'),
                               avg_difficulty=Avg('review__difficulty'),
                               avg_hours=Avg('review__hours_per_week'),
                               num_reviews=Count('review')))
        context['offerings'] = offerings

        # Compare different professors
        context['professors'] = (Professor.objects.filter(offering__course=course)
                                 .annotate(times_taught=Count('offering', distinct=True),
                                           avg_rating=Avg('offering__review__overall_rating'),
                                           avg_difficulty=Avg('offering__review__difficulty'),
                                           num_reviews=Count('offering__review', distinct=True))
                                 .order_by('-avg_rating'))

        # Graph: average rating and difficulty per semester
        reviewed = [o for o in offerings if o.num_reviews > 0]
        reviewed.sort(key=lambda o: (o.year, SEMESTER_ORDER.get(o.semester, 0)))
        if reviewed:
            labels = [f'{o.semester} {o.year} ({o.professor.last_name})' for o in reviewed]
            rating_bars = go.Bar(x=labels, y=[o.avg_rating for o in reviewed], name='Avg rating')
            difficulty_bars = go.Bar(x=labels, y=[o.avg_difficulty for o in reviewed], name='Avg difficulty')
            context['graph_div'] = plotly.offline.plot(
                {'data': [rating_bars, difficulty_bars],
                 'layout': {'title': {'text': f'{course.department} {course.number} by semester'},
                            'barmode': 'group',
                            'yaxis': {'range': [0, 5], 'title': {'text': 'Average (1-5)'}}}},
                auto_open=False, output_type='div')

        return context


class ProfessorListView(ListView):
    '''Display all professors'''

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



class StudentLoginRequiredMixin(LoginRequiredMixin):
    '''Send users to app's login page and finds their Profile'''

    def get_login_url(self):
        '''Return the URL of this app's login page'''
        return reverse('project_login')

    def get_profile(self):
        '''Return the logged in user's student Profile'''
        return Profile.objects.filter(user=self.request.user).first()


class CreateReviewView(StudentLoginRequiredMixin, CreateView):
    '''Let a logged in student write a review of one offering'''

    form_class = ReviewForm
    template_name = 'project/review_form.html'

    def get_offering(self):
        return get_object_or_404(Offering, pk=self.kwargs['pk'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['offering'] = self.get_offering()
        return context

    def form_valid(self, form):
        '''Attach the offering and the logged-in student'''
        offering = self.get_offering()
        profile = self.get_profile()

        if profile is None:
            form.add_error(None, 'Your account does not have a student profile.')
            return self.form_invalid(form)

        if Review.objects.filter(offering=offering, profile=profile).exists():
            form.add_error(None, 'You already reviewed this offering. Edit existing review instead.')
            return self.form_invalid(form)

        form.instance.offering = offering
        form.instance.profile = profile
        return super().form_valid(form)

    def get_success_url(self):
        '''Return to the offering page after saving'''
        return reverse('offering_detail', kwargs={'pk': self.object.offering.pk})


class UpdateReviewView(StudentLoginRequiredMixin, UpdateView):
    '''Let a student edit one of their own reviews'''

    model = Review
    form_class = ReviewForm
    template_name = 'project/review_form.html'
    context_object_name = 'review'

    def get_queryset(self):
        return Review.objects.filter(profile__user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['offering'] = self.object.offering
        return context

    def get_success_url(self):
        return reverse('offering_detail', kwargs={'pk': self.object.offering.pk})


class DeleteReviewView(StudentLoginRequiredMixin, DeleteView):
    '''Lets a student delete one of their own reviews'''

    model = Review
    template_name = 'project/review_confirm_delete.html'
    context_object_name = 'review'

    def get_queryset(self):
        '''Only the logged in student's own reviews can be deleted.'''
        return Review.objects.filter(profile__user=self.request.user)

    def get_success_url(self):
        '''Return to the offering page after deleting'''
        return reverse('offering_detail', kwargs={'pk': self.object.offering.pk})