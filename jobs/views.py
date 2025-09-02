from django.core.mail import send_mail
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import Job, Application
from .serializers import JobSerializer, ApplicationSerializer

class JobPostView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.role != 'recruiter':
            return Response({'error': 'Only recruiters can post jobs.'}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = JobSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(recruiter=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class JobListView(APIView):
    def get(self, request):
        jobs = Job.objects.all()
        serializer = JobSerializer(jobs, many=True)
        return Response(serializer.data)

class ApplyJobView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, job_id):
        if request.user.role != 'candidate':
            return Response({'error': 'Only candidates can apply for jobs.'}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            job = Job.objects.get(id=job_id)
        except Job.DoesNotExist:
            return Response({'error': 'Job not found.'}, status=status.HTTP_404_NOT_FOUND)

        if Application.objects.filter(job=job, candidate=request.user).exists():
            return Response({'error': 'You have already applied for this job.'}, status=status.HTTP_400_BAD_REQUEST)

        application = Application.objects.create(job=job, candidate=request.user)
        serializer = ApplicationSerializer(application)

        # Send email to candidate and recruiter
        send_mail(
            'Job Application',
            f'You have successfully applied for the job: {job.title}',
            'from@example.com',
            [request.user.email],
            fail_silently=False,
        )
        send_mail(
            'New Job Application',
            f'{request.user.username} has applied for the job: {job.title}',
            'from@example.com',
            [job.recruiter.email],
            fail_silently=False,
        )

        return Response(serializer.data, status=status.HTTP_201_CREATED)

class AppliedJobsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'candidate':
            return Response({'error': 'This functionality is for candidates only.'}, status=status.HTTP_403_FORBIDDEN)
        
        applications = Application.objects.filter(candidate=request.user)
        serializer = ApplicationSerializer(applications, many=True)
        return Response(serializer.data)

class RecruiterApplicationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'recruiter':
            return Response({'error': 'This functionality is for recruiters only.'}, status=status.HTTP_403_FORBIDDEN)
        
        applications = Application.objects.filter(job__recruiter=request.user)
        serializer = ApplicationSerializer(applications, many=True)
        return Response(serializer.data)