"""
Session model for tracking user interactions and conversations.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime
import uuid


@dataclass
class Message:
    """Individual message in a tutoring session."""
    
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    role: str = "user"  # user, assistant, system
    content: str = ""
    message_type: str = "text"  # text, image, audio
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'role': self.role,
            'content': self.content,
            'message_type': self.message_type,
            'timestamp': self.timestamp.isoformat(),
            'metadata': self.metadata
        }


@dataclass
class TutoringSession:
    """Session model for tracking user tutoring conversations."""
    
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str = ""
    topic: str = ""
    status: str = "active"  # active, completed, paused
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    # Session content
    messages: List[Message] = field(default_factory=list)
    lesson_plan: Optional[Dict] = None
    progress_markers: List[str] = field(default_factory=list)
    
    # Multimodal content tracking
    images_generated: List[str] = field(default_factory=list)
    audio_segments: List[str] = field(default_factory=list)
    
    # Analytics
    total_messages: int = 0
    session_duration: Optional[int] = None  # seconds
    
    def add_message(self, message: Message):
        """Add a message to the session."""
        self.messages.append(message)
        self.total_messages += 1
        self.updated_at = datetime.utcnow()
    
    def to_dict(self) -> Dict:
        """Convert session to dictionary for Firebase storage."""
        return {
            'session_id': self.session_id,
            'user_id': self.user_id,
            'topic': self.topic,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'messages': [msg.to_dict() for msg in self.messages],
            'lesson_plan': self.lesson_plan,
            'progress_markers': self.progress_markers,
            'images_generated': self.images_generated,
            'audio_segments': self.audio_segments,
            'total_messages': self.total_messages,
            'session_duration': self.session_duration
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'TutoringSession':
        """Create session from dictionary (Firebase data)."""
        session = cls(
            session_id=data['session_id'],
            user_id=data['user_id'],
            topic=data['topic'],
            status=data.get('status', 'active'),
            created_at=datetime.fromisoformat(data['created_at']),
            updated_at=datetime.fromisoformat(data['updated_at']),
            lesson_plan=data.get('lesson_plan'),
            progress_markers=data.get('progress_markers', []),
            images_generated=data.get('images_generated', []),
            audio_segments=data.get('audio_segments', []),
            total_messages=data.get('total_messages', 0),
            session_duration=data.get('session_duration')
        )
        
        # Reconstruct messages
        for msg_data in data.get('messages', []):
            message = Message(
                id=msg_data['id'],
                role=msg_data['role'],
                content=msg_data['content'],
                message_type=msg_data['message_type'],
                timestamp=datetime.fromisoformat(msg_data['timestamp']),
                metadata=msg_data.get('metadata', {})
            )
            session.messages.append(message)
        
        return session