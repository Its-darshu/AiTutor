"""
User model for authentication and profile management.
"""

from dataclasses import dataclass
from typing import Optional, Dict, List
from datetime import datetime


@dataclass
class User:
    """User model with Firebase integration."""
    
    uid: str
    email: str
    name: str
    profile_picture: Optional[str] = None
    created_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    
    # Learning preferences
    preferred_tone: str = "friendly"  # friendly, professional, casual
    learning_level: str = "beginner"  # beginner, intermediate, advanced
    preferred_topics: List[str] = None
    learning_style: str = "balanced"  # visual, auditory, kinesthetic, balanced
    
    # Personalization settings
    voice_enabled: bool = True
    images_enabled: bool = True
    memory_enabled: bool = True
    
    def __post_init__(self):
        if self.preferred_topics is None:
            self.preferred_topics = []
        if self.created_at is None:
            self.created_at = datetime.utcnow()
    
    def to_dict(self) -> Dict:
        """Convert user to dictionary for Firebase storage."""
        return {
            'uid': self.uid,
            'email': self.email,
            'name': self.name,
            'profile_picture': self.profile_picture,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'preferred_tone': self.preferred_tone,
            'learning_level': self.learning_level,
            'preferred_topics': self.preferred_topics,
            'learning_style': self.learning_style,
            'voice_enabled': self.voice_enabled,
            'images_enabled': self.images_enabled,
            'memory_enabled': self.memory_enabled
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'User':
        """Create user from dictionary (Firebase data)."""
        return cls(
            uid=data['uid'],
            email=data['email'],
            name=data['name'],
            profile_picture=data.get('profile_picture'),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else None,
            last_login=datetime.fromisoformat(data['last_login']) if data.get('last_login') else None,
            preferred_tone=data.get('preferred_tone', 'friendly'),
            learning_level=data.get('learning_level', 'beginner'),
            preferred_topics=data.get('preferred_topics', []),
            learning_style=data.get('learning_style', 'balanced'),
            voice_enabled=data.get('voice_enabled', True),
            images_enabled=data.get('images_enabled', True),
            memory_enabled=data.get('memory_enabled', True)
        )