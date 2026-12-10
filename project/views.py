'''
Description: Views to show detail for courses, professors and offerings
Author: Anthony Truong
Date: Fall 2026
'''

from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.db.models import Q, Avg, Count
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
import plotly
import plotly.graph_objs as go
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect
from .models import Course, Professor, Offering, Review, Profile, GradeComponent
from .forms import (ReviewForm, ProfileForm, CourseForm, ProfessorForm,
                    OfferingForm, GradeComponentForm)

# order of semesters within a year, for sorting offerings chronologically
SEMESTER_ORDER = {'Spring': 0, 'Summer': 1, 'Fall': 2}
# Grade Cutoff for CS off BU Website
GRADE_SCALE = [
    ('A', 93), ('A-', 90),
    ('B+', 87), ('B', 83), ('B-', 80),
    ('C+', 77), ('C', 73), ('C-', 70),
    ('D+', 67), ('D', 63), ('D-', 60),
]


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

# ---------------- adding courses, professors, offerings, grading ----------------

class CreateCourseView(StudentLoginRequiredMixin, CreateView):
    '''Let a logged-in student add a course to the catalog.'''

    form_class = CourseForm
    template_name = 'project/form_page.html'

    def get_context_data(self, **kwargs):
        '''Add the page title and the Cancel link.'''
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Add a course'
        context['cancel_url'] = reverse('course_list')
        return context

    def get_success_url(self):
        '''Go to the new course's page.'''
        return reverse('course_detail', kwargs={'pk': self.object.pk})


class CreateProfessorView(StudentLoginRequiredMixin, CreateView):
    '''Let a logged-in student add a professor.'''

    form_class = ProfessorForm
    template_name = 'project/form_page.html'

    def get_context_data(self, **kwargs):
        '''Add the page title and the Cancel link.'''
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Add a professor'
        context['cancel_url'] = reverse('professor_list')
        return context

    def get_success_url(self):
        '''Go to the new professor's page.'''
        return reverse('professor_detail', kwargs={'pk': self.object.pk})


class CreateOfferingView(StudentLoginRequiredMixin, CreateView):
    '''Let a logged-in student add a semester offering to a course.'''

    form_class = OfferingForm
    template_name = 'project/form_page.html'

    def get_course(self):
        '''Return the course named in the URL.'''
        return get_object_or_404(Course, pk=self.kwargs['pk'])

    def get_context_data(self, **kwargs):
        '''Add the page title, a hint about adding professors, and the Cancel link.'''
        context = super().get_context_data(**kwargs)
        course = self.get_course()
        context['page_title'] = f'Add an offering of {course.department} {course.number}'
        context['help_text'] = 'Professor not listed?'
        context['help_url'] = reverse('create_professor')
        context['help_link_text'] = 'Add a professor first.'
        context['cancel_url'] = reverse('course_detail', kwargs={'pk': course.pk})
        return context

    def form_valid(self, form):
        '''Attach the course, refusing duplicates of an existing offering.'''
        course = self.get_course()
        data = form.cleaned_data
        if Offering.objects.filter(course=course, professor=data['professor'],
                                   semester=data['semester'], year=data['year']).exists():
            form.add_error(None, 'That offering already exists.')
            return self.form_invalid(form)

        form.instance.course = course
        return super().form_valid(form)

    def get_success_url(self):
        '''Go to the new offering's page.'''
        return reverse('offering_detail', kwargs={'pk': self.object.pk})


class CreateGradeComponentView(StudentLoginRequiredMixin, CreateView):
    '''Let a logged-in student add one part of an offering's grading breakdown.'''

    form_class = GradeComponentForm
    template_name = 'project/form_page.html'

    def get_offering(self):
        '''Return the offering named in the URL.'''
        return get_object_or_404(Offering, pk=self.kwargs['pk'])

    def get_context_data(self, **kwargs):
        '''Add the title, the existing components, the remaining weight, and the Cancel link.'''
        context = super().get_context_data(**kwargs)
        offering = self.get_offering()
        components = offering.gradecomponent_set.all()
        context['page_title'] = f'Add to the grading breakdown: {offering}'
        context['existing_components'] = components
        context['remaining_weight'] = 100 - sum(c.weight for c in components)
        context['cancel_url'] = reverse('offering_detail', kwargs={'pk': offering.pk})
        return context

    def form_valid(self, form):
        '''Attach the offering and submitter, keeping the total weight at or below 100%.'''
        offering = self.get_offering()
        used = sum(c.weight for c in offering.gradecomponent_set.all())

        if used + form.cleaned_data['weight'] > 100:
            form.add_error('weight', f'Only {100 - used}% of the grade is left to assign.')
            return self.form_invalid(form)

        form.instance.offering = offering
        form.instance.submitted_by = self.get_profile()
        return super().form_valid(form)

    def get_success_url(self):
        '''Return to the offering page.'''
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

# ---------------- sign up ----------------

class SignUpView(CreateView):
    '''Create a new User and their Profile from one form'''

    form_class = ProfileForm
    template_name = 'project/signup.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('course_list')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        '''Add a UserCreationForm username and password to the context'''
        context = super().get_context_data(**kwargs)
        if 'user_form' not in context:
            context['user_form'] = UserCreationForm()
        return context

    def form_valid(self, form):
        '''Create the User, log them in, attach them to the Profile, and save.'''
        user_form = UserCreationForm(self.request.POST)

        if not user_form.is_valid():
            return self.render_to_response(
                self.get_context_data(form=form, user_form=user_form))

        user = user_form.save()
        login(self.request, user, backend='django.contrib.auth.backends.ModelBackend')
        form.instance.user = user
        return super().form_valid(form)

    def form_invalid(self, form):
        '''Show errors from both forms, keeping what the user typed.'''
        user_form = UserCreationForm(self.request.POST)
        user_form.is_valid()   
        return self.render_to_response(
            self.get_context_data(form=form, user_form=user_form))

    def get_success_url(self):
        '''Go to the course list after signing up.'''
        return reverse('course_list')


def grade_calculator(request, pk):
    '''
    Show an offering's grade components as a form. When scores are submitted calculate the current grade and the average needed on the remaining
    components to reach each letter grade
    '''
    offering = get_object_or_404(Offering, pk=pk)
    components = offering.gradecomponent_set.all()
    total_weight = sum(float(c.weight) for c in components)

    rows = []               
    errors = []             
    completed_weight = 0.0  
    weighted_sum = 0.0      

    for component in components:
        raw = request.GET.get(f'score_{component.pk}', '').strip()
        rows.append({'component': component, 'value': raw})

        if raw == '':
            continue
        try:
            score = float(raw)
        except ValueError:
            errors.append(f'"{raw}" is not a number ({component.name}).')
            continue
        if score < 0:
            errors.append(f'Scores cannot be negative ({component.name}).')
            continue

        completed_weight += float(component.weight)
        weighted_sum += score * float(component.weight)

    context = {
        'offering': offering,
        'rows': rows,
        'errors': errors,
        'total_weight': total_weight,
    }

    # Caluclates when valid scores
    if completed_weight > 0 and not errors:
        remaining_weight = total_weight - completed_weight
        results = []

        for letter, cutoff in GRADE_SCALE:
            if remaining_weight <= 0:
                needed = None
                final_grade = weighted_sum / total_weight
                status = 'Earned' if final_grade >= cutoff else 'Not reached'
            else:
                needed = (cutoff * total_weight - weighted_sum) / remaining_weight
                if needed <= 0:
                    status = 'Already secured'
                elif needed > 100:
                    status = 'Not reachable'
                else:
                    status = 'Needed'
            results.append({'letter': letter, 'cutoff': cutoff,
                            'needed': needed, 'status': status})

        context['current_grade'] = weighted_sum / completed_weight
        context['completed_weight'] = completed_weight
        context['remaining_weight'] = remaining_weight
        context['results'] = results

    return render(request, 'project/grade_calculator.html', context)