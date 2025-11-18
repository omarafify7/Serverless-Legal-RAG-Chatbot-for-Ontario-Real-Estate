/**
 * API Service Layer
 * 
 * Centralized API client for communicating with the chatbot backend.
 * Uses environment variable for API URL to support different environments.
 */

const API_BASE_URL = process.env.REACT_APP_API_URL || 
  'https://reniizzned.execute-api.us-east-2.amazonaws.com/dev';

export interface ChatMessage {
  role: 'system' | 'user' | 'assistant';
  content: string;
}

export interface ChatRequest {
  message: string;
  chat_history?: ChatMessage[];
  session_id?: string;
}

export interface ChatResponse {
  reply: string;
  chat_history: ChatMessage[];
  session_id: string;
}

/**
 * Sends a chat message to the backend API
 * 
 * @param message - The user's message/question
 * @param chatHistory - Optional conversation history for context
 * @param sessionId - Optional session ID for conversation tracking
 * @returns Promise resolving to the chat response
 * @throws Error if the API request fails
 */
export const chatAPI = {
  sendMessage: async (
    message: string, 
    chatHistory?: ChatMessage[], 
    sessionId?: string
  ): Promise<ChatResponse> => {
    const requestBody: ChatRequest = {
      message,
      chat_history: chatHistory,
      session_id: sessionId,
    };

    try {
      const response = await fetch(`${API_BASE_URL}/chatbot`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody),
      });

      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(
          `API request failed: ${response.status} ${response.statusText}. ${errorText}`
        );
      }

      const data: ChatResponse = await response.json();
      return data;
    } catch (error) {
      if (error instanceof Error) {
        throw new Error(`Failed to send message: ${error.message}`);
      }
      throw new Error('Failed to send message: Unknown error');
    }
  },
};

/**
 * Get the current API base URL
 * Useful for debugging or displaying connection status
 */
export const getApiBaseUrl = (): string => {
  return API_BASE_URL;
};

