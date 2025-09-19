"""
Lesson model for structured learning content.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime
import uuid


@dataclass
class QuizQuestion:
    """Individual quiz question in a lesson."""
    
    question: str
    options: List[str]
    correct_answer: int
    explanation: str
    difficulty: str = "medium"  # easy, medium, hard
    
    def to_dict(self) -> Dict:
        return {
            'question': self.question,
            'options': self.options,
            'correct_answer': self.correct_answer,
            'explanation': self.explanation,
            'difficulty': self.difficulty
        }


@dataclass
class LessonSegment:
    """Individual segment within a lesson."""
    
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    heading: str = ""
    content: str = ""
    image_prompt: Optional[str] = None
    image_url: Optional[str] = None
    audio_text: Optional[str] = None
    quiz_questions: List[QuizQuestion] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'heading': self.heading,
            'content': self.content,
            'image_prompt': self.image_prompt,
            'image_url': self.image_url,
            'audio_text': self.audio_text,
            'quiz_questions': [q.to_dict() for q in self.quiz_questions]
        }


@dataclass
class Lesson:
    """Complete lesson structure with metadata and content."""
    
    lesson_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    title: str = ""
    topic: str = ""
    difficulty_level: str = "beginner"  # beginner, intermediate, advanced
    estimated_duration: int = 0  # minutes
    
    # Learning objectives
    objectives: List[str] = field(default_factory=list)
    prerequisites: List[str] = field(default_factory=list)
    
    # Lesson content
    segments: List[LessonSegment] = field(default_factory=list)
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    created_by: str = "claude_sonnet_4"  # AI model that generated this
    user_id: Optional[str] = None
    
    # Analytics
    completion_rate: float = 0.0
    average_quiz_score: Optional[float] = None
    
    def add_segment(self, segment: LessonSegment):
        """Add a segment to the lesson."""
        self.segments.append(segment)
    
    def calculate_progress(self, completed_segments: List[str]) -> float:
        """Calculate lesson completion percentage."""
        if not self.segments:
            return 0.0
        
        completed_count = sum(1 for seg in self.segments if seg.id in completed_segments)
        return (completed_count / len(self.segments)) * 100
    
    def to_dict(self) -> Dict:
        """Convert lesson to dictionary for storage/API response."""
        return {
            'lesson_id': self.lesson_id,
            'title': self.title,
            'topic': self.topic,
            'difficulty_level': self.difficulty_level,
            'estimated_duration': self.estimated_duration,
            'objectives': self.objectives,
            'prerequisites': self.prerequisites,
            'segments': [seg.to_dict() for seg in self.segments],
            'created_at': self.created_at.isoformat(),
            'created_by': self.created_by,
            'user_id': self.user_id,
            'completion_rate': self.completion_rate,
            'average_quiz_score': self.average_quiz_score
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Lesson':
        """Create lesson from dictionary."""
        lesson = cls(
            lesson_id=data['lesson_id'],
            title=data['title'],
            topic=data['topic'],
            difficulty_level=data.get('difficulty_level', 'beginner'),
            estimated_duration=data.get('estimated_duration', 0),
            objectives=data.get('objectives', []),
            prerequisites=data.get('prerequisites', []),
            created_at=datetime.fromisoformat(data['created_at']),
            created_by=data.get('created_by', 'claude_sonnet_4'),
            user_id=data.get('user_id'),
            completion_rate=data.get('completion_rate', 0.0),
            average_quiz_score=data.get('average_quiz_score')
        )
        
        # Reconstruct segments
        for seg_data in data.get('segments', []):
            segment = LessonSegment(
                id=seg_data['id'],
                heading=seg_data['heading'],
                content=seg_data['content'],
                image_prompt=seg_data.get('image_prompt'),
                image_url=seg_data.get('image_url'),
                audio_text=seg_data.get('audio_text')
            )
            
            # Reconstruct quiz questions
            for q_data in seg_data.get('quiz_questions', []):
                quiz = QuizQuestion(
                    question=q_data['question'],
                    options=q_data['options'],
                    correct_answer=q_data['correct_answer'],
                    explanation=q_data['explanation'],
                    difficulty=q_data.get('difficulty', 'medium')
                )
                segment.quiz_questions.append(quiz)
            
            lesson.segments.append(segment)
        
        return lesson