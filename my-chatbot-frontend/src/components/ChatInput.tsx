import React, { useRef, useEffect } from "react";

interface ChatInputProps {
  input: string;
  setInput: (input: string) => void;
  onSend: () => void;
  isTyping: boolean;
  isDisclaimerOpen: boolean;
  setIsDisclaimerOpen: (open: boolean) => void;
}

const ChatInput: React.FC<ChatInputProps> = ({ 
  input, 
  setInput, 
  onSend, 
  isTyping, 
  isDisclaimerOpen, 
  setIsDisclaimerOpen 
}) => {
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      const scrollHeight = textareaRef.current.scrollHeight;
      textareaRef.current.style.height = `${Math.min(scrollHeight, 120)}px`;
    }
  }, [input]);

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  };

  return (
    <div className="fixed bottom-0 left-0 right-0 px-2 sm:px-4 py-2 sm:py-4 bg-transparent">
      <div className="max-w-3xl mx-auto">
        <div className="flex items-end gap-2 sm:gap-4 bg-chat-bg/70 backdrop-blur-md rounded-2xl p-2 sm:p-4 shadow-lg">
          <div className="flex-1 bg-input-bg/80 backdrop-blur-sm rounded-2xl shadow-lg transition-all duration-200">
            <textarea
              ref={textareaRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              rows={1}
              className="w-full bg-transparent overflow-hidden rounded-xl outline-none px-3 sm:px-5 py-3 sm:py-4 text-gray-100 placeholder-gray-500 font-sans text-xs sm:text-sm resize-none"
              placeholder="Type your message..."
              disabled={isTyping}
              style={{ 
                minHeight: '40px', 
                maxHeight: '120px',
                lineHeight: '1.5rem'
              }}
            />
          </div>
          <button
            onClick={onSend}
            disabled={isTyping || !input.trim()}
            className={`p-2 mb-3 sm:p-3 bg-message-user text-white rounded-full transition-all duration-200 transform hover:scale-105 focus:ring-2 focus:ring-message-user focus:ring-opacity-50 ${
              (isTyping || !input.trim()) ? 'opacity-50 cursor-not-allowed' : 'hover:opacity-90'
            }`}
          >
            <svg className="w-4 h-4 sm:w-5 sm:h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
            </svg>
          </button>
        </div>
        
        <div className="mt-2 bg-chat-bg/70 backdrop-blur-md rounded-2xl p-2 sm:p-4 shadow-lg">
          <button 
            onClick={() => setIsDisclaimerOpen(!isDisclaimerOpen)}
            className="flex items-center gap-1 text-xs text-gray-500 hover:text-gray-400 transition-colors w-full sm:w-auto"
          >
            <span>Disclaimer</span>
            <svg 
              className={`w-3 h-3 sm:w-4 sm:h-4 transform transition-transform duration-200 ${isDisclaimerOpen ? 'rotate-180' : ''}`} 
              fill="none" 
              stroke="currentColor" 
              viewBox="0 0 24 24"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
            </svg>
          </button>
          <div 
            className={`overflow-hidden transition-all duration-200 ease-in-out ${
              isDisclaimerOpen ? 'max-h-[200px] sm:max-h-48 opacity-100' : 'max-h-0 opacity-0'
            }`}
          >
            <div className="text-left w-full text-[10px] sm:text-xs text-gray-500 pt-2">
              <span className="block">
                Do not share any personal, confidential, or sensitive information with Philer AI Assistant. Responses generated are for general information purposes only and do not constitute legal, professional, or expert advice of any kind. Philer AI Assistant may generate errors; users should verify information. Philer is not liable for any action, omission, or decision based on its responses. Consult a qualified professional for tailored advice.
              </span>
            </div>
          </div>
        </div>          
      </div>
    </div>
  );
};

export default ChatInput; 