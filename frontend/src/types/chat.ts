
export type Message = {
  id?: number;
  role: "user" | "assistant";
  content: string;
};

export type Conversation = {
  id: number;
  title: string;
};

export type ChatResponse = {
  conversation_id: number;
  question: string;
  answer: string;
  user_message_id: number;
  assistant_message_id: number;
};

export type History = {
  conversation_id: number;
  messages: {
    message_id: number;
    role: "user" | "assistant";
    content: string;
    created_at?: string;
  }[];
};
