"""
Tutor controller for lesson generation and multimodal interactions.
"""

from typing import Dict, List, Optional, Tuple
import json

from ..models.user import User
from ..models.lesson import Lesson, LessonSegment, QuizQuestion
from ..models.session import TutoringSession, Message
from ..services.claude_service import ClaudeService
from ..services.huggingface_service import HuggingFaceService
from ..services.vision_service import VisionService
from ..services.memory_service import MemoryService
from ..services.firebase_service import FirebaseService


class TutorController:
    """Handles tutoring logic, lesson generation, and multimodal content."""
    
    def __init__(self):
        self.claude_service = ClaudeService()
        self.hf_service = HuggingFaceService()
        self.vision_service = VisionService()
        self.memory_service = MemoryService()
        self.firebase_service = FirebaseService()
    
    def generate_lesson(self, user_id: str, topic: str, additional_context: str = "") -> Optional[Lesson]:
        """
        Generate a comprehensive lesson for the given topic.
        
        Args:
            user_id: User ID for personalization
            topic: Topic to teach
            additional_context: Additional context or specific requests
            
        Returns:
            Generated Lesson object or None if failed
        """
        try:
            # Get user profile for personalization
            user = self.firebase_service.get_user(user_id)
            if not user:
                return None
            
            # Get user memory context
            memory_context = self.memory_service.get_context_for_user(user_id, topic)
            
            # Build personalized prompt for Claude Sonnet 4
            prompt = self._build_lesson_prompt(user, topic, additional_context, memory_context)
            
            # Generate lesson structure with Claude
            lesson_response = self.claude_service.generate_lesson_plan(prompt)
            if not lesson_response:
                return None
            
            # Parse response and create lesson object
            lesson = self._parse_lesson_response(lesson_response, user_id, topic)
            
            # Generate images for lesson segments
            if user.images_enabled:
                self._generate_lesson_images(lesson)
            
            # Save lesson to Firebase
            self.firebase_service.save_lesson(lesson)
            
            return lesson
            
        except Exception as e:
            print(f"Failed to generate lesson: {e}")
            return None
    
    def start_tutoring_session(self, user_id: str, topic: str) -> Optional[TutoringSession]:
        """
        Start a new tutoring session.
        
        Args:
            user_id: User ID
            topic: Topic for the session
            
        Returns:
            New TutoringSession object or None if failed
        """
        try:
            session = TutoringSession(
                user_id=user_id,
                topic=topic,
                status="active"
            )
            
            # Add welcome message
            welcome_msg = Message(
                role="assistant",
                content=f"Welcome! I'm excited to help you learn about {topic}. Let's start with understanding your current knowledge level.",
                message_type="text"
            )
            session.add_message(welcome_msg)
            
            # Save session
            self.firebase_service.save_session(session)
            
            return session
            
        except Exception as e:
            print(f"Failed to start tutoring session: {e}")
            return None
    
    def process_user_message(self, session_id: str, user_message: str) -> Optional[Dict]:
        """
        Process user message and generate AI response.
        
        Args:
            session_id: Session ID
            user_message: User's message
            
        Returns:
            Response dictionary with text, image, and audio content
        """
        try:
            # Get session
            session = self.firebase_service.get_session(session_id)
            if not session:
                return None
            
            # Add user message to session
            user_msg = Message(
                role="user",
                content=user_message,
                message_type="text"
            )
            session.add_message(user_msg)
            
            # Get user for personalization
            user = self.firebase_service.get_user(session.user_id)
            if not user:
                return None
            
            # Get memory context
            memory_context = self.memory_service.get_context_for_user(session.user_id, session.topic)
            
            # Build conversation context
            conversation_history = [msg.to_dict() for msg in session.messages[-10:]]  # Last 10 messages
            
            # Generate response with Claude
            prompt = self._build_conversation_prompt(user, session.topic, conversation_history, memory_context)
            ai_response = self.claude_service.generate_response(prompt)
            
            if not ai_response:
                return None
            
            # Parse response
            response_data = self._parse_ai_response(ai_response)
            
            # Generate image if needed
            if response_data.get('image_prompt') and user.images_enabled:
                image_url = self.vision_service.generate_image(response_data['image_prompt'])
                response_data['image_url'] = image_url
            
            # Add AI message to session
            ai_msg = Message(
                role="assistant",
                content=response_data['text'],
                message_type="text",
                metadata=response_data
            )
            session.add_message(ai_msg)
            
            # Update session
            self.firebase_service.update_session(session)
            
            # Store interaction in memory
            self.memory_service.store_interaction(session.user_id, user_message, response_data['text'], session.topic)
            
            return response_data
            
        except Exception as e:
            print(f"Failed to process user message: {e}")
            return None
    
    def generate_quiz(self, user_id: str, topic: str, difficulty: str = "medium") -> Optional[List[QuizQuestion]]:
        """
        Generate quiz questions for a topic.
        
        Args:
            user_id: User ID
            topic: Topic for quiz
            difficulty: Difficulty level
            
        Returns:
            List of QuizQuestion objects
        """
        try:
            user = self.firebase_service.get_user(user_id)
            if not user:
                return None
            
            prompt = self._build_quiz_prompt(user, topic, difficulty)
            quiz_response = self.claude_service.generate_quiz(prompt)
            
            if not quiz_response:
                return None
            
            # Parse quiz response
            quiz_questions = self._parse_quiz_response(quiz_response)
            
            return quiz_questions
            
        except Exception as e:
            print(f"Failed to generate quiz: {e}")
            return None
    
    def _build_lesson_prompt(self, user: User, topic: str, additional_context: str, memory_context: str) -> str:
        """Build personalized prompt for lesson generation."""
        prompt = f"""
SYSTEM: You are Claude Sonnet 4, an expert AI tutor. Create a comprehensive, engaging lesson that adapts to the user's profile. Output MUST be valid JSON with the specified structure.

USER_PROFILE:
- Name: {user.name}
- Learning Level: {user.learning_level}
- Preferred Tone: {user.preferred_tone}
- Learning Style: {user.learning_style}
- Voice Enabled: {user.voice_enabled}
- Images Enabled: {user.images_enabled}

{memory_context}

INSTRUCTION: Create a lesson on "{topic}" with the following structure:
{{
    "title": "Clear, engaging title",
    "difficulty_level": "{user.learning_level}",
    "estimated_duration": minutes_as_integer,
    "objectives": ["learning objective 1", "learning objective 2", "learning objective 3"],
    "segments": [
        {{
            "heading": "Segment title",
            "content": "Main teaching content (2-3 paragraphs)",
            "image_prompt": "Detailed prompt for diagram/visual if images enabled, null otherwise",
            "audio_text": "Text to be spoken if voice enabled, null otherwise",
            "quiz_questions": [
                {{
                    "question": "Question text",
                    "options": ["A", "B", "C", "D"],
                    "correct_answer": 0,
                    "explanation": "Why this answer is correct",
                    "difficulty": "easy"
                }}
            ]
        }}
    ]
}}

Additional Context: {additional_context}

Remember:
- Use {user.preferred_tone} tone throughout
- Adapt content complexity to {user.learning_level} level
- Include 3-5 segments
- Each segment should have 1-2 quiz questions
- Image prompts should be detailed and educational
- Audio text should be natural for text-to-speech
"""
        return prompt
    
    def _build_conversation_prompt(self, user: User, topic: str, conversation_history: List[Dict], memory_context: str) -> str:
        """Build prompt for conversational tutoring."""
        prompt = f"""
SYSTEM: You are a {user.preferred_tone} AI tutor helping {user.name} learn about {topic}. Respond naturally to continue the conversation. Adapt your teaching to their {user.learning_level} level.

{memory_context}

CONVERSATION_HISTORY:
{json.dumps(conversation_history[-5:], indent=2)}

Respond with JSON:
{{
    "text": "Your response text",
    "image_prompt": "Image prompt if visual would help, null otherwise",
    "audio_text": "Text for TTS if different from main text, null otherwise",
    "teaching_action": "explain|quiz|encourage|clarify"
}}

Guidelines:
- Keep responses concise but helpful
- Ask follow-up questions to assess understanding
- Suggest visuals when they would clarify concepts
- Use encouraging language
- Adapt complexity to user's responses
"""
        return prompt
    
    def _build_quiz_prompt(self, user: User, topic: str, difficulty: str) -> str:
        """Build prompt for quiz generation."""
        return f"""
Create 5 {difficulty} quiz questions about {topic} for a {user.learning_level} learner.

Output JSON:
{{
    "questions": [
        {{
            "question": "Question text",
            "options": ["A", "B", "C", "D"],
            "correct_answer": 0,
            "explanation": "Explanation",
            "difficulty": "{difficulty}"
        }}
    ]
}}
"""
    
    def _parse_lesson_response(self, response: str, user_id: str, topic: str) -> Lesson:
        """Parse Claude's lesson response into Lesson object."""
        try:
            data = json.loads(response)
            
            lesson = Lesson(
                title=data['title'],
                topic=topic,
                difficulty_level=data['difficulty_level'],
                estimated_duration=data['estimated_duration'],
                objectives=data['objectives'],
                user_id=user_id
            )
            
            for seg_data in data['segments']:
                segment = LessonSegment(
                    heading=seg_data['heading'],
                    content=seg_data['content'],
                    image_prompt=seg_data.get('image_prompt'),
                    audio_text=seg_data.get('audio_text')
                )
                
                for q_data in seg_data.get('quiz_questions', []):
                    question = QuizQuestion(
                        question=q_data['question'],
                        options=q_data['options'],
                        correct_answer=q_data['correct_answer'],
                        explanation=q_data['explanation'],
                        difficulty=q_data.get('difficulty', 'medium')
                    )
                    segment.quiz_questions.append(question)
                
                lesson.add_segment(segment)
            
            return lesson
            
        except Exception as e:
            print(f"Failed to parse lesson response: {e}")
            raise
    
    def _parse_ai_response(self, response: str) -> Dict:
        """Parse AI response into structured data."""
        try:
            return json.loads(response)
        except:
            # Fallback for non-JSON responses
            return {
                "text": response,
                "image_prompt": None,
                "audio_text": None,
                "teaching_action": "explain"
            }
    
    def _parse_quiz_response(self, response: str) -> List[QuizQuestion]:
        """Parse quiz response into QuizQuestion objects."""
        try:
            data = json.loads(response)
            questions = []
            
            for q_data in data['questions']:
                question = QuizQuestion(
                    question=q_data['question'],
                    options=q_data['options'],
                    correct_answer=q_data['correct_answer'],
                    explanation=q_data['explanation'],
                    difficulty=q_data.get('difficulty', 'medium')
                )
                questions.append(question)
            
            return questions
            
        except Exception as e:
            print(f"Failed to parse quiz response: {e}")
            return []
    
    def _generate_lesson_images(self, lesson: Lesson):
        """Generate images for lesson segments that have image prompts."""
        for segment in lesson.segments:
            if segment.image_prompt:
                image_url = self.vision_service.generate_image(segment.image_prompt)
                segment.image_url = image_url