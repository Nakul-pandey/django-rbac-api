from rest_framework.permissions import BasePermission

class IsProfessorOrStudent(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.role in ['professor', 'student']

    

class IsProfessor(BasePermission):
    def has_permission(self, request, view):
        return  request.user and request.user.is_authenticated and request.user.role == 'professor'
    
class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return  request.user.is_authenticated and request.user.role == 'student'
    