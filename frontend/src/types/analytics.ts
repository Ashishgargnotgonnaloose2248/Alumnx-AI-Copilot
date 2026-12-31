
export type FeedbackCount = {
  sentiment: string;
  total: number;
};

export type FeedbackTrend = {
  date: string;
  happy: number;
  neutral: number;
  not_happy: number;
};

export type UsageTrend = {
  date: string;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  estimated_cost_usd: number;
};

export type Stats = {
  success: boolean;
  feedback: {
    feedback_summary: {
      total_feedback: number;
      counts: {
        happy: number;
        neutral: number;
        not_happy: number;
      };
    };
    category_breakdown: {
      category: string;
      total: number;
    }[];
    sentiment_sources: {
      human_provided: FeedbackCount[];
      ai_evaluated: FeedbackCount[];
    };
    feedback_trends: FeedbackTrend[];
  };
  usage: {
    summary: {
      input_tokens: number;
      output_tokens: number;
      total_tokens: number;
      estimated_cost_usd: number;
      actual_cost_usd: number;
      total_operations: number;
    };
    trends: UsageTrend[];
  };
  conversations: {
    total_conversations: number;
    conversations_today: number;
    conversations_last_7_days: number;
    total_messages: number;
    user_messages: number;
    assistant_messages: number;
  };
};
