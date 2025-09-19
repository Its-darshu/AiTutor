"""
Memory model for user personalization and learning history.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid


@dataclass
class MemoryItem:
    """Individual memory item for user personalization."""
    
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str = ""
    content: str = ""
    memory_type: str = "preference"  # preference, fact, interaction, achievement
    importance: float = 1.0  # 0.0 to 1.0
    
    # Vector embedding for similarity search
    embedding: Optional[List[float]] = None
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_accessed: datetime = field(default_factory=datetime.utcnow)
    access_count: int = 0
    
    # Context
    session_id: Optional[str] = None
    topic: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        """Convert memory item to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'content': self.content,
            'memory_type': self.memory_type,
            'importance': self.importance,
            'embedding': self.embedding,
            'created_at': self.created_at.isoformat(),
            'last_accessed': self.last_accessed.isoformat(),
            'access_count': self.access_count,
            'session_id': self.session_id,
            'topic': self.topic,
            'tags': self.tags
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'MemoryItem':
        """Create memory item from dictionary."""
        return cls(
            id=data['id'],
            user_id=data['user_id'],
            content=data['content'],
            memory_type=data.get('memory_type', 'preference'),
            importance=data.get('importance', 1.0),
            embedding=data.get('embedding'),
            created_at=datetime.fromisoformat(data['created_at']),
            last_accessed=datetime.fromisoformat(data['last_accessed']),
            access_count=data.get('access_count', 0),
            session_id=data.get('session_id'),
            topic=data.get('topic'),
            tags=data.get('tags', [])
        )


@dataclass
class UserMemory:
    """Complete memory profile for a user."""
    
    user_id: str
    
    # Short-term memory (current session)
    short_term: List[MemoryItem] = field(default_factory=list)
    
    # Long-term memory (persistent across sessions)
    long_term: List[MemoryItem] = field(default_factory=list)
    
    # Quick access preferences
    preferences: Dict[str, Any] = field(default_factory=dict)
    
    # Memory management settings
    max_short_term: int = 50
    max_long_term: int = 500
    auto_promote_threshold: float = 0.8  # Promote to long-term if importance > threshold
    
    def add_memory(self, memory_item: MemoryItem, promote_to_long_term: bool = False):
        """Add a memory item to short-term or long-term memory."""
        if promote_to_long_term or memory_item.importance >= self.auto_promote_threshold:
            self.long_term.append(memory_item)
            self._cleanup_long_term()
        else:
            self.short_term.append(memory_item)
            self._cleanup_short_term()
    
    def search_memories(self, query: str, memory_type: Optional[str] = None, limit: int = 5) -> List[MemoryItem]:
        """Search memories by content similarity (simplified version)."""
        all_memories = self.short_term + self.long_term
        
        if memory_type:
            all_memories = [m for m in all_memories if m.memory_type == memory_type]
        
        # Simple text matching (in production, use embedding similarity)
        query_lower = query.lower()
        matching_memories = [
            m for m in all_memories 
            if query_lower in m.content.lower() or any(tag.lower() in query_lower for tag in m.tags)
        ]
        
        # Sort by importance and recency
        matching_memories.sort(key=lambda x: (x.importance, x.last_accessed), reverse=True)
        
        return matching_memories[:limit]
    
    def get_context_for_prompt(self, current_topic: Optional[str] = None, limit: int = 3) -> str:
        """Get relevant memory context for AI prompt."""
        relevant_memories = []
        
        # Get topic-specific memories
        if current_topic:
            topic_memories = [m for m in self.long_term + self.short_term if m.topic == current_topic]
            relevant_memories.extend(topic_memories[:2])
        
        # Get high-importance general memories
        general_memories = [
            m for m in self.long_term 
            if m.memory_type in ['preference', 'fact'] and m.importance > 0.7
        ]
        relevant_memories.extend(general_memories[:limit - len(relevant_memories)])
        
        if not relevant_memories:
            return ""
        
        context_items = [f"- {m.content}" for m in relevant_memories[:limit]]
        return "User Context:\n" + "\n".join(context_items)
    
    def _cleanup_short_term(self):
        """Remove old items from short-term memory if it exceeds limit."""
        if len(self.short_term) > self.max_short_term:
            # Keep most recent and important items
            self.short_term.sort(key=lambda x: (x.importance, x.created_at), reverse=True)
            self.short_term = self.short_term[:self.max_short_term]
    
    def _cleanup_long_term(self):
        """Remove old items from long-term memory if it exceeds limit."""
        if len(self.long_term) > self.max_long_term:
            # Keep most important and frequently accessed items
            self.long_term.sort(key=lambda x: (x.importance, x.access_count), reverse=True)
            self.long_term = self.long_term[:self.max_long_term]
    
    def to_dict(self) -> Dict:
        """Convert user memory to dictionary."""
        return {
            'user_id': self.user_id,
            'short_term': [m.to_dict() for m in self.short_term],
            'long_term': [m.to_dict() for m in self.long_term],
            'preferences': self.preferences,
            'max_short_term': self.max_short_term,
            'max_long_term': self.max_long_term,
            'auto_promote_threshold': self.auto_promote_threshold
        }