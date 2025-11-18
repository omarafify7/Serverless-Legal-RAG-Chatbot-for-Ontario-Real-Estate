export interface Message {
  text: string;
  sender: 'user' | 'bot';
  timestamp?: Date;
}

export interface ChatState {
  messages: Message[];
  input: string;
  isTyping: boolean;
  isOpen: boolean;
  error: string | null;
} 