import React from "react";

const TypingIndicator: React.FC = () => (
  <div className="flex space-x-2 p-3 bg-message-ai rounded-2xl rounded-bl-none w-fit">
    <div className="w-2 h-2 bg-gray-400 rounded-full animate-pulse" style={{ animationDelay: "0ms" }}></div>
    <div className="w-2 h-2 bg-gray-400 rounded-full animate-pulse" style={{ animationDelay: "200ms" }}></div>
    <div className="w-2 h-2 bg-gray-400 rounded-full animate-pulse" style={{ animationDelay: "400ms" }}></div>
  </div>
);

export default TypingIndicator