import React from 'react';
import PhilerLogo from '../images/philer_logo.jpeg';

interface ChatHeaderProps {
  title: string;
  isOpen: boolean;
  onToggle: () => void;
}

const ChatHeader: React.FC<ChatHeaderProps> = ({ title, isOpen, onToggle }) => {
  return (
    <div className="bg-[#2a2a2a] text-white p-4 rounded-t-xl flex justify-between items-center cursor-pointer border-b border-[#333333]" onClick={onToggle}>
      <div className="flex items-center">
        <div className="w-14 h-10 rounded-lg bg-gradient-to-br from-[#1a9fff] to-[#0d8ae5] flex items-center justify-center mr-3">
          <img src={PhilerLogo} alt="Philer Logo" className="w-full h-full object-cover rounded-lg" />
        </div>
        <div className="flex flex-col">
          <span className="font-semibold text-lg font-['Inter']">{title}</span>
          <span className="italic text-xs text-[#848484] pr-6">Please consult our licensed real estate lawyers for specific inquiries.</span>
        </div>
      </div>
      <button className="w-8 h-8 rounded-lg bg-[#333333] hover:bg-[#404040] transition-colors flex items-center justify-center">
        {isOpen ? "−" : "+"}
      </button>
    </div>
  );
};

export default ChatHeader; 