import React, { useState } from 'react';

const ImageViewer = ({ imageUrl, altText }) => {
  const [isLoading, setIsLoading] = useState(true);
  const [hasError, setHasError] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false);

  const handleImageLoad = () => {
    setIsLoading(false);
    setHasError(false);
  };

  const handleImageError = () => {
    setIsLoading(false);
    setHasError(true);
  };

  const toggleExpanded = () => {
    setIsExpanded(!isExpanded);
  };

  if (!imageUrl) return null;

  return (
    <div className="bg-purple-50 p-4 rounded-lg">
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-medium text-purple-800">Visual Explanation</h3>
        <button
          onClick={toggleExpanded}
          className="text-purple-600 hover:text-purple-800 text-sm"
        >
          {isExpanded ? 'Collapse' : 'Expand'}
        </button>
      </div>

      <div className={`relative ${isExpanded ? 'max-w-full' : 'max-w-md'} mx-auto`}>
        {isLoading && (
          <div className="flex items-center justify-center h-48 bg-gray-100 rounded-lg">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-purple-600"></div>
            <span className="ml-2 text-gray-600">Loading image...</span>
          </div>
        )}

        {hasError && (
          <div className="flex items-center justify-center h-48 bg-gray-100 rounded-lg">
            <div className="text-center text-gray-500">
              <svg className="w-12 h-12 mx-auto mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
              <p>Failed to load image</p>
            </div>
          </div>
        )}

        <img
          src={imageUrl}
          alt={altText || 'Educational diagram'}
          onLoad={handleImageLoad}
          onError={handleImageError}
          className={`
            w-full h-auto rounded-lg shadow-md transition-all duration-300
            ${isLoading || hasError ? 'hidden' : 'block'}
            ${isExpanded ? 'cursor-zoom-out' : 'cursor-zoom-in'}
            hover:shadow-lg
          `}
          onClick={toggleExpanded}
        />

        {!isLoading && !hasError && (
          <div className="mt-2 text-center">
            <p className="text-sm text-purple-600">
              Click to {isExpanded ? 'collapse' : 'expand'}
            </p>
          </div>
        )}
      </div>

      {/* Image Controls */}
      {!isLoading && !hasError && (
        <div className="mt-3 flex justify-center space-x-2">
          <button
            onClick={() => window.open(imageUrl, '_blank')}
            className="px-3 py-1 text-sm bg-purple-100 text-purple-700 rounded hover:bg-purple-200 transition-colors"
          >
            Open in New Tab
          </button>
          
          <button
            onClick={() => {
              const link = document.createElement('a');
              link.href = imageUrl;
              link.download = `diagram-${Date.now()}.png`;
              link.click();
            }}
            className="px-3 py-1 text-sm bg-purple-100 text-purple-700 rounded hover:bg-purple-200 transition-colors"
          >
            Download
          </button>
        </div>
      )}
    </div>
  );
};

export default ImageViewer;