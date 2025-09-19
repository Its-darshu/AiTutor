import React, { useState, useEffect } from 'react';
import { useAuth } from '../../hooks/useAuth';
import VoicePlayer from './VoicePlayer';
import ImageViewer from './ImageViewer';

const LessonPanel = () => {
  const { user } = useAuth();
  const [currentLesson, setCurrentLesson] = useState(null);
  const [currentSegment, setCurrentSegment] = useState(0);
  const [loading, setLoading] = useState(false);
  const [topic, setTopic] = useState('');

  const generateLesson = async () => {
    if (!topic.trim()) {
      alert('Please enter a topic to learn about');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('/api/tutor/generate-lesson', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({ topic: topic.trim() })
      });

      if (response.ok) {
        const lesson = await response.json();
        setCurrentLesson(lesson);
        setCurrentSegment(0);
      } else {
        throw new Error('Failed to generate lesson');
      }
    } catch (error) {
      console.error('Error generating lesson:', error);
      alert('Failed to generate lesson. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const nextSegment = () => {
    if (currentLesson && currentSegment < currentLesson.segments.length - 1) {
      setCurrentSegment(currentSegment + 1);
    }
  };

  const previousSegment = () => {
    if (currentSegment > 0) {
      setCurrentSegment(currentSegment - 1);
    }
  };

  const getCurrentSegment = () => {
    return currentLesson?.segments[currentSegment];
  };

  return (
    <div className="lesson-panel">
      {/* Header */}
      <div className="lesson-header">
        <h2 className="lesson-title">Interactive Lesson</h2>
        <p className="lesson-subtitle">Personalized learning experience</p>
        
        {/* Topic Input */}
        <div className="lesson-input-container">
          <input
            type="text"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="What would you like to learn about?"
            className="lesson-input"
            onKeyPress={(e) => e.key === 'Enter' && generateLesson()}
            disabled={loading}
          />
          <button
            onClick={generateLesson}
            disabled={loading || !topic.trim()}
            className="lesson-generate-btn"
          >
            {loading ? '⚡ Generating...' : '✨ Generate Lesson'}
          </button>
        </div>
      </div>

      {/* Lesson Content */}
      <div className="lesson-content">
        {loading && (
          <div className="lesson-loading">
            <div className="loading-spinner"></div>
            <span>Creating your personalized lesson...</span>
          </div>
        )}

        {currentLesson && !loading && (
          <div className="lesson-display">
            {/* Lesson Header */}
            <div className="lesson-overview">
              <h1 className="lesson-main-title">{currentLesson.title}</h1>
              
              <div className="lesson-meta">
                <span className="lesson-meta-item">📚 {currentLesson.difficulty_level}</span>
                <span className="lesson-meta-item">⏱️ {currentLesson.estimated_duration} min</span>
                <span className="lesson-meta-item">📍 {currentSegment + 1} of {currentLesson.segments.length}</span>
              </div>
              
              {/* Learning Objectives */}
              <div className="lesson-objectives">
                <h3 className="objectives-title">Learning Objectives:</h3>
                <ul className="objectives-list">
                  {currentLesson.objectives.map((objective, index) => (
                    <li key={index}>{objective}</li>
                  ))}
                </ul>
              </div>
            </div>

            {/* Current Segment */}
            {getCurrentSegment() && (
              <div className="lesson-segment">
                <h2 className="segment-heading">{getCurrentSegment().heading}</h2>
                
                <div className="segment-content">
                  <p className="segment-text">
                    {getCurrentSegment().content}
                  </p>
                </div>

                {/* Image */}
                {getCurrentSegment().image_url && user.images_enabled && (
                  <ImageViewer 
                    imageUrl={getCurrentSegment().image_url}
                    altText={getCurrentSegment().heading}
                  />
                )}

                {/* Voice */}
                {getCurrentSegment().audio_text && user.voice_enabled && (
                  <VoicePlayer text={getCurrentSegment().audio_text} />
                )}

                {/* Quiz Questions */}
                {getCurrentSegment().quiz_questions && getCurrentSegment().quiz_questions.length > 0 && (
                  <div className="lesson-quiz">
                    <h3 className="quiz-title">Quick Check:</h3>
                    {getCurrentSegment().quiz_questions.map((question, qIndex) => (
                      <div key={qIndex} className="quiz-question">
                        <p className="question-text">{question.question}</p>
                        <div className="question-options">
                          {question.options.map((option, oIndex) => (
                            <label key={oIndex} className="option-label">
                              <input 
                                type="radio" 
                                name={`question-${qIndex}`}
                                className="option-input"
                              />
                              <span className="option-text">{option}</span>
                            </label>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {!currentLesson && !loading && (
          <div className="lesson-empty">
            <div className="empty-icon">📚</div>
            <p className="empty-text">Enter a topic above to generate your personalized lesson</p>
          </div>
        )}
      </div>

      {/* Navigation */}
      {currentLesson && (
        <div className="lesson-navigation">
          <button
            onClick={previousSegment}
            disabled={currentSegment === 0}
            className="nav-btn nav-btn-secondary"
          >
            ← Previous
          </button>
          
          <span className="nav-progress">
            Step {currentSegment + 1} of {currentLesson.segments.length}
          </span>
          
          <button
            onClick={nextSegment}
            disabled={currentSegment === currentLesson.segments.length - 1}
            className="nav-btn nav-btn-primary"
          >
            Next →
          </button>
        </div>
      )}
    </div>
  );
};

export default LessonPanel;