from django.urls import path
from .views import JobPostView, JobListView, ApplyJobView, AppliedJobsView, RecruiterApplicationsView

urlpatterns = [
    path('post/', JobPostView.as_view(), name='job-post'),
    path('list/', JobListView.as_view(), name='job-list'),
    path('apply/<int:job_id>/', ApplyJobView.as_view(), name='apply-job'),
    path('applied/', AppliedJobsView.as_view(), name='applied-jobs'),
    path('applications/', RecruiterApplicationsView.as_view(), name='recruiter-applications'),
]
