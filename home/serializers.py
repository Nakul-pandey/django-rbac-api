from rest_framework import serializers  
from .models import *
import re

class UserSerializer(serializers.ModelSerializer):

    password_confirm = serializers.CharField(write_only =True)

    class Meta:
        model =User
        fields =['id', 'email', 'username', 'first_name', 'last_name', 'role', 'password', 'password_confirm']
        extra_kwargs = {
            'password': {'write_only': True}
        }



    def validate_email(self, value):
        if not value.endswith('@gmail.com'):
            raise serializers.ValidationError("only '@gmail.com' emails are allowed")
        return value
    
    def validate_username (self, value):
        if len(value) < 4:
            raise serializers.ValidationError("username must be atleast 4 character long")
        if value == "admin":
            raise serializers.ValidationError("Username not allowed")
        return value
    
    def validate_password(self, value):
        if len(value)< 8:
            raise serializers.ValidationError("Password must be atleast 8 character long")
        
        if not re.search(r'[A-Z]',value):
            raise serializers.ValidationError("Password must contain atleast one uppercase letter")
        
        if not re.search(r'[0-9]',value):
            raise serializers.ValidationError("Password must contain atleast one digit")
        return value
    
    def validate(self,data):
        if data.get('password') != data.get('password_confirm'):
            raise serializers.ValidationError("passwords donot match")
  
        if data['first_name'].lower() == data['last_name'].lower():
            raise serializers.ValidationError("first name and last name cannor be the same")
        return data
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
    
class CourseSerializer(serializers.ModelSerializer):
    professor = serializers.StringRelatedField(read_only =True)

    class Meta:
        model= Course
        fields= ['id', 'title', 'description', 'professor', 'is_active']


class EnrollmentSerializer(serializers.ModelSerializer):
    student = serializers.StringRelatedField(read_only=True)
    course  = serializers.StringRelatedField(read_only=True)

    class Meta:
        model  = Enrollment
        fields = ['id', 'student', 'course', 'enrolled_on']
        read_only_fields = ['enrolled_on']