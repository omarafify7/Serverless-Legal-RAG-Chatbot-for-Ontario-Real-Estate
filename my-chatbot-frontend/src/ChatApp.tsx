import React, { useState, useEffect } from "react";
import PhilerLogoPng from './images/philer_logo.png';
import ChatMessages from "./components/ChatMessages";
import ChatInput from "./components/ChatInput";
import TypingIndicator from "./components/ChatTypingIndicator";
import { chatAPI } from "./services/api";

interface Message {
  text: string;
  sender: "user" | "bot";
  timestamp?: Date;
}

const ChatApp: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const [isDisclaimerOpen, setIsDisclaimerOpen] = useState(() => {
    const saved = localStorage.getItem('disclaimerOpen');
    return saved ? JSON.parse(saved) : true;
  });

  useEffect(() => {
    localStorage.setItem('disclaimerOpen', JSON.stringify(isDisclaimerOpen));
  }, [isDisclaimerOpen]);

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMessage: Message = {
      text: input, 
      sender: "user",
      timestamp: new Date()
    };
    setMessages((prev) => [...prev, userMessage]);
    const currentInput = input;
    setInput("");
    setIsTyping(true);

    try {
      const response = await chatAPI.sendMessage(currentInput);
      setIsTyping(false);
      const botMessage: Message = {
        text: response.reply, 
        sender: "bot",
        timestamp: new Date()
      };
      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      console.error("Error sending message:", error);
      setIsTyping(false);
      const errorMessage: Message = {
        text: "Sorry, I'm having trouble connecting. Please try again later.", 
        sender: "bot",
        timestamp: new Date()
      };
      setMessages((prev) => [...prev, errorMessage]);
    }
  };

  return (
    <div className="flex flex-col h-screen bg-chat-bg">
      <div className="h-16 sm:h-20 bg-chat-bg border-b border-border-color flex items-center px-4 sm:px-8 sticky top-0 z-10">
        <div className="flex items-center gap-3">
          <img src={PhilerLogoPng} alt="Philer Logo" className="w-8 h-8 sm:w-10 sm:h-10 rounded-lg object-cover" />
          <h1 className="text-lg sm:text-xl font-semibold text-white">Philer AI Assistant</h1>
        </div>
      </div>

      <div className="flex-1 flex flex-col overflow-hidden">
        <div className="flex-1 overflow-y-auto">
          <div className="h-full flex flex-col">
            <ChatMessages messages={messages} isDisclaimerOpen={isDisclaimerOpen} />
            {isTyping && (
              <div className="px-4 sm:px-8 py-2 bg-chat-bg absolute bottom-32">
                <TypingIndicator />
              </div>
            )}
          </div>
        </div>

        <div className="relative z-10 flex-shrink-0">
          <ChatInput
            input={input}
            setInput={setInput}
            onSend={sendMessage}
            isTyping={isTyping}
            isDisclaimerOpen={isDisclaimerOpen}
            setIsDisclaimerOpen={setIsDisclaimerOpen}
          />
        </div>
      </div>
    </div>
  );
};

export default ChatApp;