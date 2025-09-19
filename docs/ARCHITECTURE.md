# 🏗️ System Architecture - Multimodal Personal Tutor

## Overview

The Multimodal Personal Tutor employs a microservices-inspired architecture with clear separation of concerns, enabling scalability, maintainability, and independent deployment of components.

## 🎯 Architecture Principles

### 1. **Separation of Concerns**
- Frontend handles UI/UX and user interactions
- Backend manages business logic and AI orchestration
- External services provide specialized capabilities (AI, storage, etc.)

### 2. **Scalability First**
- Stateless services enable horizontal scaling
- Redis for session management and caching
- Firebase for persistent, distributed storage

### 3. **Real-time Capabilities**
- WebSocket connections for streaming TTS
- Server-Sent Events for real-time updates
- Asynchronous processing for AI model calls

### 4. **Security & Privacy**
- JWT-based authentication
- Content filtering and safety checks
- User data encryption at rest and in transit

## 🔧 System Components

### Frontend Layer (React SPA)

```
┌─────────────────────────────────────────────────┐
│                 React Frontend                  │
├─────────────────────────────────────────────────┤
│  Components/                                    │
│  ├── Auth/ (Google OAuth)                      │
│  ├── Tutor/ (Lessons, Chat, Voice, Images)     │
│  ├── Profile/ (User preferences)               │
│  └── Common/ (Shared UI components)            │
├─────────────────────────────────────────────────┤
│  Services/                                      │
│  ├── API client (Axios)                        │
│  ├── WebSocket client                          │
│  └── Firebase client                           │
├─────────────────────────────────────────────────┤
│  Hooks/                                         │
│  ├── useAuth (Authentication)                  │
│  ├── useWebSocket (Real-time communication)    │
│  └── useAudioPlayer (Voice playback)           │
└─────────────────────────────────────────────────┘
```

**Key Technologies:**
- React 18 with functional components and hooks
- Tailwind CSS for styling
- Web Audio API for streaming audio playback
- Google OAuth for authentication

### Backend Layer (Flask API)

```
┌─────────────────────────────────────────────────┐
│                Flask Backend                    │
├─────────────────────────────────────────────────┤
│  Routes/ (API Endpoints)                        │
│  ├── /auth (Authentication)                     │
│  ├── /tutor (Lesson generation, chat)          │
│  ├── /memory (User personalization)            │
│  └── /ws (WebSocket handlers)                  │
├─────────────────────────────────────────────────┤
│  Controllers/ (Business Logic)                  │
│  ├── AuthController                            │
│  ├── TutorController                           │
│  └── MemoryController                          │
├─────────────────────────────────────────────────┤
│  Services/ (External Integrations)              │
│  ├── ClaudeService (AI reasoning)              │
│  ├── HuggingFaceService (Fine-tuned models)    │
│  ├── VisionService (Image generation)          │
│  ├── SpeechService (TTS streaming)             │
│  ├── MemoryService (Personalization)           │
│  └── FirebaseService (Data persistence)        │
├─────────────────────────────────────────────────┤
│  ML/ (Machine Learning)                         │
│  ├── models/ (Checkpoints, tokenizers)         │
│  ├── training/ (Fine-tuning scripts)           │
│  └── inference/ (Model serving)                │
└─────────────────────────────────────────────────┘
```

**Key Technologies:**
- Flask with SocketIO for WebSocket support
- Gunicorn with Eventlet workers for async processing
- Redis for session management and caching
- Firebase Admin SDK for data operations

## 🔀 Data Flow Architecture

### 1. **User Authentication Flow**

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant G as Google OAuth
    participant FB as Firebase

    U->>F: Click "Sign in with Google"
    F->>G: Request OAuth token
    G->>F: Return ID token
    F->>B: POST /auth/google-login
    B->>G: Verify ID token
    B->>FB: Get/Create user profile
    B->>F: Return JWT + user data
    F->>U: Redirect to dashboard
```

### 2. **Lesson Generation Flow**

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant C as Claude API
    participant V as Vision Service
    participant FB as Firebase

    U->>F: Request lesson on topic
    F->>B: POST /tutor/generate-lesson
    B->>FB: Get user preferences
    B->>C: Generate lesson plan
    C->>B: Return structured lesson
    B->>V: Generate educational images
    V->>B: Return image URLs
    B->>FB: Save lesson
    B->>F: Return complete lesson
    F->>U: Display interactive lesson
```

### 3. **Real-time Chat Flow**

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant C as Claude API
    participant T as TTS Service
    participant M as Memory Service

    U->>F: Send chat message
    F->>B: WebSocket message
    B->>M: Get user context
    B->>C: Generate AI response
    C->>B: Return response
    B->>T: Generate speech
    T->>B: Stream audio chunks
    B->>F: Stream audio via WebSocket
    B->>M: Store interaction
    F->>U: Play streamed audio
```

## 🗄️ Data Architecture

### Storage Strategy

#### Firebase Firestore (Primary Database)
```
aitutor/
├── users/
│   ├── {userId}/
│   │   ├── profile (User model)
│   │   ├── sessions/ (TutoringSession models)
│   │   ├── lessons/ (Lesson models)
│   │   └── memory/ (UserMemory models)
├── analytics/
│   └── sessions/ (Usage analytics)
└── admin/
    └── config/ (System configuration)
```

#### Redis (Cache & Sessions)
```
Cache Keys:
- user_session:{userId} (Session data)
- lesson_cache:{lessonId} (Generated lessons)
- memory_context:{userId} (Quick memory access)
- model_cache:{modelId} (ML model outputs)
```

### Data Models

#### User Model
```python
@dataclass
class User:
    uid: str
    email: str
    name: str
    profile_picture: Optional[str]
    preferred_tone: str  # friendly, professional, casual
    learning_level: str  # beginner, intermediate, advanced
    voice_enabled: bool
    images_enabled: bool
    memory_enabled: bool
```

#### Lesson Model
```python
@dataclass
class Lesson:
    lesson_id: str
    title: str
    topic: str
    difficulty_level: str
    segments: List[LessonSegment]
    objectives: List[str]
    created_by: str  # "claude_sonnet_4"
```

#### Memory Model
```python
@dataclass
class MemoryItem:
    id: str
    user_id: str
    content: str
    memory_type: str  # preference, fact, interaction
    importance: float
    embedding: Optional[List[float]]
    created_at: datetime
```

## 🌐 Network Architecture

### API Gateway Pattern
```
Internet → Load Balancer → API Gateway → Microservices
```

### WebSocket Architecture
```
Client ←→ SocketIO Server ←→ Redis Pub/Sub ←→ Background Workers
```

### Content Delivery
```
Static Assets → CDN
Images → Firebase Storage
Audio Streams → Direct WebSocket
```

## 🔒 Security Architecture

### Authentication & Authorization
```
Google OAuth → JWT Tokens → Route Protection → Resource Access
```

### Data Protection
```
Client ←[HTTPS]→ Load Balancer ←[TLS]→ Backend ←[Encrypted]→ Database
```

### Content Safety Pipeline
```
User Input → Preprocessing → Safety Filter → AI Processing → Output Filter → User
```

## 📈 Scalability Design

### Horizontal Scaling Points

1. **Frontend**: CDN + Multiple deployment regions
2. **API Gateway**: Load balancer with health checks
3. **Backend Services**: Stateless containers
4. **Database**: Firebase auto-scaling
5. **Cache**: Redis cluster
6. **ML Models**: GPU node pools

### Performance Optimization

#### Caching Strategy
```
L1: Browser cache (static assets)
L2: CDN cache (images, JS bundles)
L3: Redis cache (API responses, sessions)
L4: Firebase cache (user profiles)
```

#### Async Processing
```
Real-time: WebSocket responses
Background: Model fine-tuning, analytics
Queued: Email notifications, backups
```

## 🏗️ Deployment Architecture

### Development Environment
```
docker-compose up -d
├── Backend (Flask dev server)
├── Frontend (React dev server)
├── Redis (Docker container)
└── Firebase Emulator
```

### Production Environment
```
Kubernetes Cluster
├── Frontend Pods (Nginx + React)
├── Backend Pods (Gunicorn + Flask)
├── Redis Cluster
├── Monitoring Stack (Prometheus + Grafana)
└── External Services (Firebase, Claude API)
```

## 🔧 Technology Stack Summary

### Frontend
- **Framework**: React 18
- **Styling**: Tailwind CSS
- **State**: Context API + hooks
- **Build**: Create React App + Custom webpack
- **Testing**: Jest + React Testing Library

### Backend
- **Framework**: Flask + Flask-SocketIO
- **WSGI**: Gunicorn with Eventlet workers
- **Cache**: Redis
- **Database**: Firebase Firestore
- **Testing**: pytest + Factory Boy

### AI/ML
- **Primary LLM**: Claude Sonnet 4 (via API)
- **Fine-tuning**: Hugging Face Transformers + LoRA
- **Vision**: Stable Diffusion + Custom prompts
- **Voice**: Streaming TTS (Deepgram/Coqui)
- **Memory**: Sentence Transformers for embeddings

### Infrastructure
- **Containers**: Docker + Docker Compose
- **Orchestration**: Kubernetes
- **Monitoring**: Prometheus + Grafana
- **CI/CD**: GitHub Actions
- **Security**: Let's Encrypt + JWT

## 🎯 Architecture Benefits

### For Development
✅ **Clear boundaries** between components  
✅ **Independent testing** of each layer  
✅ **Parallel development** of frontend/backend  
✅ **Easy debugging** with structured logging  

### For Production
✅ **Horizontal scaling** of stateless services  
✅ **High availability** with redundancy  
✅ **Performance optimization** with caching  
✅ **Security** through defense in depth  

### For Maintenance
✅ **Modular updates** without full redeployment  
✅ **Technology flexibility** (swap components)  
✅ **Monitoring & observability** built-in  
✅ **Documentation** auto-generated from code  

---

*This architecture provides a solid foundation for the 24-hour hackathon while being enterprise-ready for future scaling.*