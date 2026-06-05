from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework import exceptions
from rest_framework.permissions import IsAuthenticated,AllowAny
from rest_framework.exceptions import PermissionDenied
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action

from django.utils import timezone
from datetime import timedelta
from home.authentication import JWTAuthentication, create_access_token, create_refresh_token,decode_access_token
from home.models import *
from home.permissions import *
from home.serializers import *


class RegisterAPIView(APIView):  
    permission_classes =[AllowAny]
    authentication_classes = []

    def post (self, request:Request):
        user = request.data
        print (f'user data received: {user}')

        if User.objects.filter(email = user['email']).exists():
            raise exceptions.APIException('email already exists!')

        if User.objects.filter(username = user['username']).exists():
            raise exceptions.APIException('Username already exists!')

        if user['password'] != user['password_confirm']:
            raise exceptions.APIException('Password do not match!')
        

        serializer =UserSerializer(data =user)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    

class LoginAPIView(APIView):
    permission_classes =[AllowAny]
    authentication_classes = []

    def post (self,request):
        email = request.data['email']
        password = request.data['password']

        user = User.objects.filter(email=email).first()
        if user is None:
            raise exceptions.AuthenticationFailed('invalid credentials')
        
        if not user.check_password(password):
            raise exceptions.AuthenticationFailed('invalid password')
        
        access_token = create_access_token(user)
        refresh_token = create_refresh_token(user)

        UserToken.objects.create(
            user=user,
            token= refresh_token,
            expired_at = timezone.now()+ timedelta(days = 7)
        )
        response =Response()
        response.set_cookie(key= 'refresh_token',value= refresh_token, httponly=True)
        response.data = {
            'access_token': access_token,
            'refresh_token': refresh_token
        }
        return response
                 

class UserAPIView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsProfessorOrStudent]

    def get(self, request:Request):
        user = request.user
        serializer = UserSerializer(user)
        return Response({
            'user': serializer.data,
            'role': user.role,
            'is_professor': user.role == 'professor',
            'is_student': user.role == 'student',
            'is_admin': user.role == 'admin'
            
        })
    
class LogoutAPIView(APIView):
        authentication_classes = [JWTAuthentication]
        permission_classes = [IsAuthenticated]

        def post (self,request:Request):
            refresh_token = request.data.get('refresh_token') or request.COOKIES.get('refresh_token')

            if not refresh_token:
                return Response({'detail': 'Refresh token missing '}, status = 400)
            
            UserToken.objects.filter(token = refresh_token).delete()

            response:Response = Response({
                'status': 'success',
                'message': 'logged out successfully'
            }, status= 200)

            response.delete_cookie(key= 'refresh_token')
            return response
        


class CourseViewSet(ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        user = self.request.user
        if user.role !='professor':
            raise PermissionDenied('only professor can create the courses ')
        
        title = serializer.validated_data.get('title')
        print(f'Creating course with title {title} for user: {user}')

        if Course.objects.filter(title= title, professor= user ).exists():
            raise exceptions.ValidationError('Course with this title already exists for this professor')
        serializer.save(professor=user)


    @action(detail=False, methods = ['get'], url_path='my_courses', permission_classes = [IsProfessor])
    def my_courses(self,request):
        user = request.user
        if user.role != 'professor':
            raise PermissionDenied("only professors can access their own courses")
        
        courses = Course.objects.filter(professor = user)
        serializer = self.get_serializer(courses, many=True)
        return Response(serializer.data)
    


    def perform_update(self, serializer):
        course = self.get_object()
        user = self.request.user

        print(f"User details : {user}")

        if user.role!= 'professor' or course.professor!= user:
            raise PermissionDenied("You can only update your own courses. ")
        serializer.save()



    @action (detail=True, methods=['post'], permission_classes =[IsStudent])
    def enroll (self, request, pk= None):
        course = self.get_object()
        student =request.user

        if Enrollment.objects.filter(course =course, student= student).exists():
            return Response({'detail': 'Already enrolled'}, status=400)
        Enrollment.objects.create(course= course, student= student)
        return Response ({'detail': 'Enrolled successfully'})

        


