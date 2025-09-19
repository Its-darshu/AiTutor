"""
Authentication controller for user management and Google OAuth.
"""

from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta
import jwt
import requests

from ..models.user import User
from ..services.firebase_service import FirebaseService
from ..config.settings import Config


class AuthController:
    """Handles authentication logic and user management."""
    
    def __init__(self):
        self.firebase_service = FirebaseService()
        self.secret_key = Config.SECRET_KEY
        self.token_expiry = timedelta(hours=24)
    
    def verify_google_token(self, id_token: str) -> Optional[Dict]:
        """
        Verify Google ID token and extract user information.
        
        Args:
            id_token: Google ID token from frontend
            
        Returns:
            User information dict or None if invalid
        """
        try:
            # Verify token with Google
            response = requests.get(
                f"https://oauth2.googleapis.com/tokeninfo?id_token={id_token}"
            )
            
            if response.status_code == 200:
                user_info = response.json()
                
                # Validate token audience (your app's client ID)
                if user_info.get('aud') != Config.GOOGLE_CLIENT_ID:
                    return None
                
                return {
                    'uid': user_info['sub'],
                    'email': user_info['email'],
                    'name': user_info.get('name', ''),
                    'profile_picture': user_info.get('picture', '')
                }
        except Exception as e:
            print(f"Google token verification failed: {e}")
            return None
    
    def authenticate_user(self, id_token: str) -> Tuple[Optional[User], Optional[str]]:
        """
        Authenticate user with Google token and return user + JWT.
        
        Args:
            id_token: Google ID token
            
        Returns:
            Tuple of (User object, JWT token) or (None, None) if failed
        """
        google_user = self.verify_google_token(id_token)
        if not google_user:
            return None, None
        
        # Get or create user in Firebase
        user = self.firebase_service.get_user(google_user['uid'])
        if not user:
            # Create new user
            user = User(
                uid=google_user['uid'],
                email=google_user['email'],
                name=google_user['name'],
                profile_picture=google_user['profile_picture'],
                created_at=datetime.utcnow(),
                last_login=datetime.utcnow()
            )
            self.firebase_service.create_user(user)
        else:
            # Update last login
            user.last_login = datetime.utcnow()
            self.firebase_service.update_user(user)
        
        # Generate JWT token
        jwt_token = self.generate_jwt_token(user)
        
        return user, jwt_token
    
    def generate_jwt_token(self, user: User) -> str:
        """
        Generate JWT token for authenticated user.
        
        Args:
            user: User object
            
        Returns:
            JWT token string
        """
        payload = {
            'uid': user.uid,
            'email': user.email,
            'exp': datetime.utcnow() + self.token_expiry,
            'iat': datetime.utcnow()
        }
        
        return jwt.encode(payload, self.secret_key, algorithm='HS256')
    
    def verify_jwt_token(self, token: str) -> Optional[str]:
        """
        Verify JWT token and return user ID.
        
        Args:
            token: JWT token string
            
        Returns:
            User ID if valid, None if invalid
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            return payload.get('uid')
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    def update_user_preferences(self, user_id: str, preferences: Dict) -> bool:
        """
        Update user learning preferences.
        
        Args:
            user_id: User ID
            preferences: Dictionary of preferences to update
            
        Returns:
            True if successful, False otherwise
        """
        try:
            user = self.firebase_service.get_user(user_id)
            if not user:
                return False
            
            # Update allowed preference fields
            allowed_fields = [
                'preferred_tone', 'learning_level', 'preferred_topics',
                'learning_style', 'voice_enabled', 'images_enabled', 'memory_enabled'
            ]
            
            for field in allowed_fields:
                if field in preferences:
                    setattr(user, field, preferences[field])
            
            self.firebase_service.update_user(user)
            return True
            
        except Exception as e:
            print(f"Failed to update user preferences: {e}")
            return False
    
    def get_user_profile(self, user_id: str) -> Optional[User]:
        """
        Get user profile information.
        
        Args:
            user_id: User ID
            
        Returns:
            User object or None if not found
        """
        return self.firebase_service.get_user(user_id)