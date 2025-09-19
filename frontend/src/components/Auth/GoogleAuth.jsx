import React, { useState } from 'react';
import { useAuth } from '../../hooks/useAuth';

const GoogleAuth = () => {
  const [isLoading, setIsLoading] = useState(false);
  const { login } = useAuth();

  const handleGoogleSignIn = async (response) => {
    setIsLoading(true);
    try {
      await login(response.credential);
    } catch (error) {
      console.error('Login failed:', error);
      alert('Login failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  React.useEffect(() => {
    // Initialize Google Sign-In
    if (window.google) {
      window.google.accounts.id.initialize({
        client_id: process.env.REACT_APP_GOOGLE_CLIENT_ID,
        callback: handleGoogleSignIn,
        auto_select: false,
        cancel_on_tap_outside: true,
      });

      window.google.accounts.id.renderButton(
        document.getElementById('google-signin-button'),
        {
          theme: 'outline',
          size: 'large',
          type: 'standard',
          text: 'signin_with',
          shape: 'rectangular',
          logo_alignment: 'left',
          width: 280,
        }
      );
    }
  }, []);

  return (
    <div className="bg-white p-8 rounded-lg shadow-xl max-w-md w-full mx-4">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Welcome to AiTutor
        </h1>
        <p className="text-gray-600">
          Your multimodal personal learning assistant
        </p>
      </div>

      <div className="space-y-6">
        <div className="text-center">
          <h2 className="text-lg font-semibold text-gray-800 mb-4">
            Get Started
          </h2>
          <p className="text-sm text-gray-600 mb-6">
            Sign in with Google to begin your personalized learning journey
          </p>
        </div>

        {isLoading ? (
          <div className="flex justify-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          </div>
        ) : (
          <div className="flex justify-center">
            <div id="google-signin-button"></div>
          </div>
        )}

        <div className="text-xs text-center text-gray-500 space-y-2">
          <p>🎯 Personalized lessons adapted to your learning style</p>
          <p>🎙️ Interactive voice responses and explanations</p>
          <p>🖼️ Visual diagrams and illustrations</p>
          <p>🧠 AI that remembers your preferences and progress</p>
        </div>
      </div>

      <div className="mt-8 pt-6 border-t border-gray-200">
        <p className="text-xs text-center text-gray-400">
          By signing in, you agree to our Terms of Service and Privacy Policy
        </p>
      </div>
    </div>
  );
};

export default GoogleAuth;