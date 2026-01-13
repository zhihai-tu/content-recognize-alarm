import axios from 'axios';
import type {
  Ticket,
  TicketListResponse,
  TicketCreateRequest,
  TicketUpdateRequest,
  Statistics,
  SensitiveWord
} from '@/types';

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    // 可以在这里添加token等
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

// 工单相关API
export const ticketApi = {
  // 创建工单
  create: (data: TicketCreateRequest): Promise<Ticket> => {
    return api.post('/tickets/', data);
  },

  // 获取工单列表
  list: (params: {
    page?: number;
    page_size?: number;
    status?: string;
    risk_level?: string;
  }): Promise<TicketListResponse> => {
    return api.get('/tickets/', { params });
  },

  // 获取工单详情
  get: (ticketId: string): Promise<Ticket> => {
    return api.get(`/tickets/${ticketId}`);
  },

  // 更新工单
  update: (ticketId: string, data: TicketUpdateRequest): Promise<Ticket> => {
    return api.patch(`/tickets/${ticketId}`, data);
  },

  // 删除工单
  delete: (ticketId: string): Promise<void> => {
    return api.delete(`/tickets/${ticketId}`);
  },

  // 重新分析
  reanalyze: (ticketId: string): Promise<Ticket> => {
    return api.get(`/tickets/${ticketId}/reanalyze`);
  }
};

// 统计相关API
export const statisticsApi = {
  // 获取统计数据
  get: (): Promise<Statistics> => {
    return api.get('/statistics');
  }
};

// 敏感词相关API
export const sensitiveWordApi = {
  // 获取敏感词列表
  list: (category?: string): Promise<{ total: number; items: SensitiveWord[] }> => {
    return api.get('/sensitive-words', { params: { category } });
  },

  // 添加敏感词
  add: (data: {
    word: string;
    category: string;
    severity: number;
    description?: string;
  }): Promise<SensitiveWord> => {
    return api.post('/sensitive-words', data);
  },

  // 删除敏感词
  delete: (wordId: number): Promise<void> => {
    return api.delete(`/sensitive-words/${wordId}`);
  }
};

// 获取分类列表
export const getCategoriesApi = (): Promise<{ categories: string[] }> => {
  return api.get('/categories');
};

// 健康检查
export const healthCheckApi = (): Promise<any> => {
  return api.get('/health');
};

export default api;
