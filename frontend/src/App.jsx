import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './hooks/useAuth';
import { AuthProvider } from './hooks/useAuth';

// Components
import GoogleAuth from './components/Auth/GoogleAuth';
import AuthGuard from './components/Auth/AuthGuard';
import Header from './components/Common/Header';
import Sidebar from './components/Common/Sidebar';
import LessonPanel from './components/Tutor/LessonPanel';
import ChatInterface from './components/Tutor/ChatInterface';
import UserProfile from './components/Profile/UserProfile';
import LoadingSpinner from './components/Common/LoadingSpinner';

// Styles
import './styles/components.css';

function AppContent() {
  const { user, loading } = useAuth();

  if (loading) {
    return <LoadingSpinner />;
  }

  if (!user) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <GoogleAuth />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 ml-64">
          <Routes>
            <Route path="/" element={<Navigate to="/tutor" replace />} />
            <Route 
              path="/tutor" 
              element={
                <AuthGuard>
                  <div className="flex h-screen pt-16">
                    <div className="w-2/3 border-r border-gray-200">
                      <LessonPanel />
                    </div>
                    <div className="w-1/3">
                      <ChatInterface />
                    </div>
                  </div>
                </AuthGuard>
              } 
            />
            <Route 
              path="/profile" 
              element={
                <AuthGuard>
                  <UserProfile />
                </AuthGuard>
              } 
            />
            <Route path="*" element={<Navigate to="/tutor" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}

function App() {
  return (
    <AuthProvider>
      <Router>
        <AppContent />
      </Router>
    </AuthProvider>
  );
}

export default App;