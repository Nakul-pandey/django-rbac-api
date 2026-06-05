import jwt 
from datetime import datetime, timezone, timedelta
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from  rest_framework.exceptions import AuthenticationFailed
from home.models import User
import os
from dotenv import load_dotenv

load_dotenv()


class JWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = get_authorization_header(request).split()

        if not auth_header or  len (auth_header) !=2:
            raise AuthenticationFailed('Authorization header is malformed')
        if  auth_header[0].lower() != b'bearer':
            raise AuthenticationFailed('Authorization header must start with bearer')
        
        try:
            token = auth_header[1].decode('utf-8')
        except UnicodeDecodeError:
            raise AuthenticationFailed("Invalid token encoding")
        
        try:
            payload = decode_access_token(token)
            user_id = payload['user_id']
            user= User.objects.get(pk= user_id)
        except User.DoesNotExist:
            raise AuthenticationFailed('User not found ')
        except Exception as e:
            raise AuthenticationFailed(f"Token validation error: {str(e)}")
        
        return (user,None)

def create_access_token(user:User):
    payload = {
        'user_id': user.id,
        'username':user.username,
        'role': user.role,
        'iat': datetime.now(timezone.utc),
        'exp': datetime.now(timezone.utc)+ timedelta(hours=24)
      }
    secret = os.getenv('JWT_SECRET_KEY', 'default_secret')
    return jwt.encode(payload,secret,algorithm='HS256')


def decode_access_token(token:str):
    SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'default_secret')
    try:
        payload = jwt.decode(token,SECRET_KEY,algorithms= ['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        raise Exception("Token expired")
    except jwt.InvalidTokenError:
        raise Exception("Invalid Token")



def create_refresh_token(user:User):
    payload = {
        'user_id': user.id,
        'iat': datetime.now(timezone.utc),
        'exp': datetime.now(timezone.utc)+ timedelta(days =7)
      }
    secret = os.getenv('JWT_REFRESH_SECRET_KEY', 'default_secret')
    return jwt.encode(payload,secret,algorithm='HS256')