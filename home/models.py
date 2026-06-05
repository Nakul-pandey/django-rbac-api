from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ADMIN = 'admin'
    PROFESSOR = 'professor'
    STUDENT = 'student'

    ROLE_CHOICES =[
        (ADMIN, 'Admin'),
        (PROFESSOR, 'professor'),
        (STUDENT, 'student')
    ]

    role= models.CharField(max_length=10,choices=ROLE_CHOICES)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    email= models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    def __str__(self):
        return self.email
    


class UserToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tokens')
    token = models.CharField(max_length=255, unique= True)
    created_at =models.DateTimeField(auto_now_add=True)
    expired_at = models.DateTimeField()

    def __str__(self):
        return f"Token for {self.user.email} (Expires: {self.expired_at})"
    


class Course(models.Model):
    title = models.CharField(max_length= 100)
    description= models.TextField(blank = True)
    professor = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role':'professor'}, related_name= 'course_created')
    is_active = models.BooleanField(default = True)

    class Meta:
        unique_together = ['title', 'professor']

    def __str__(self):
        return self.title
    

class Enrollment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'student'},related_name='enrollments')
    course = models.ForeignKey(Course, on_delete= models.CASCADE, related_name = 'enrollments')
    enrolled_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['student', 'course']

    def __str__(self):
        return f"{self.student.username} enrolled in {self.course.title}"
    
