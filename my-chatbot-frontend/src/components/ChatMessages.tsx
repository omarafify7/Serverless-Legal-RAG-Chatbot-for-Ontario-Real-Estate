import { marked } from 'marked';
import { useRef, useEffect } from 'react';
import PhilerLogo from '../images/philer_logo.jpeg'

interface Message {
  text: string;
  sender: "user" | "bot";
  timestamp?: Date;
}

const ChatMessages: React.FC<{ messages: Message[]; isDisclaimerOpen: boolean }> = ({ messages, isDisclaimerOpen }) => {
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (messages.length > 0) {
      messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages]);

  return (
    <div 
      className="flex-1 px-4 py-6 sm:px-8 sm:py-8 space-y-6 bg-chat-bg"
    >
      {messages.length === 0 ? (
        <div className="flex flex-col items-center justify-center min-h-[calc(100vh-280px)] text-center">
          <img src={PhilerLogo} alt="Philer Logo" className="w-20 h-20 sm:w-24 sm:h-24 mb-6 rounded-xl object-cover" />
          <h2 className="text-xl sm:text-2xl font-semibold text-white mb-3">Philer AI Assistant</h2>
          <p className="text-gray-400 max-w-md text-sm sm:text-base">Ask me anything about Real Estate Closings and Refinancing.</p>
        </div>
      ) : (
        <div className="overflow-y-auto scrollbar-thin scrollbar-track-transparent scrollbar-thumb-gray-600 scrollbar-thumb-rounded">
          {messages.map((msg, index) => (
            <div
              key={index}
              className={`flex ${msg.sender === "user" ? "justify-end" : "justify-start"} mb-6`}
              style={{ animation: "fadeIn 0.3s ease-in-out" }}
            >
              <div className="flex flex-col max-w-[85%] sm:max-w-[80%] gap-1">
                <div className="flex items-center gap-2">
                  {msg.sender === "bot" && (
                    <div className="w-6 h-6 sm:w-8 sm:h-8 rounded-full bg-message-user flex items-center justify-center flex-shrink-0">
                      <img src={PhilerLogo} alt="Philer Logo" className="w-full h-full rounded-full object-cover" />
                    </div>
                  )}
                  <div
                    className={`px-2.5 sm:px-3 shadow-lg ${
                      msg.sender === "user"
                        ? "bg-message-user text-white rounded-2xl rounded-br-sm"
                        : "bg-message-ai text-gray-100 rounded-2xl rounded-bl-sm"
                    }`}
                  >
                    <div 
                      className="text-xs sm:text-sm break-words leading-relaxed font-sans prose prose-invert max-w-none"
                      dangerouslySetInnerHTML={{ __html: marked.parse(msg.text, { async: false }) as string }}
                    />
                  </div>
                </div>
                <span className={`text-xs text-gray-500  ${msg.sender === "user" ? "text-right" : "text-left"}`}>
                  {msg.timestamp ? new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''}
                </span>
              </div>
            </div>
          ))}
          <div ref={messagesEndRef} />
        </div>
      )}
    </div>
  );
};

export default ChatMessages;