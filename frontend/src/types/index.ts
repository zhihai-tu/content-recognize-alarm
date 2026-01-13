// 工单类型定义
export enum RiskLevel {
  HIGH = 'high',
  MEDIUM = 'medium',
  LOW = 'low',
  NONE = 'none'
}

export enum TicketStatus {
  PENDING = 'pending',
  IN_PROGRESS = 'in_progress',
  RESOLVED = 'resolved',
  CLOSED = 'closed'
}

export interface KeywordMatch {
  word: string;
  category: string;
  severity: number;
  count: number;
}

export interface Ticket {
  id: number;
  ticket_id: string;
  content: string;
  customer_name?: string;
  customer_contact?: string;
  
  risk_level: RiskLevel;
  risk_score: number;
  sentiment_score: number;
  
  matched_keywords?: KeywordMatch[];
  keyword_categories?: string[];
  
  ai_analysis?: string;
  ai_summary?: string;
  entities?: Record<string, string[]>;
  
  status: TicketStatus;
  priority: number;
  
  assigned_to?: string;
  handler_notes?: string;
  resolved_at?: string;
  
  alert_triggered: boolean;
  alert_sent_at?: string;
  
  created_at: string;
  updated_at: string;
}

export interface TicketListResponse {
  total: number;
  items: Ticket[];
  page: number;
  page_size: number;
}

export interface TicketCreateRequest {
  content: string;
  customer_name?: string;
  customer_contact?: string;
}

export interface TicketUpdateRequest {
  status?: TicketStatus;
  assigned_to?: string;
  handler_notes?: string;
}

export interface Statistics {
  total_tickets: number;
  pending_tickets: number;
  high_risk_tickets: number;
  medium_risk_tickets: number;
  low_risk_tickets: number;
  resolved_tickets: number;
  average_risk_score: number;
  recent_alerts: number;
}

export interface SensitiveWord {
  id: number;
  word: string;
  category: string;
  severity: number;
  enabled: boolean;
  description?: string;
  created_at: string;
}

export interface WebSocketMessage {
  type: 'connected' | 'alert' | 'pong';
  data?: any;
  message?: string;
  timestamp: string;
}
