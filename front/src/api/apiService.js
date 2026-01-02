// API Service Layer - Centralized API calls
import axios from 'axios';

// Use relative URL - Vite proxy handles /api requests in development
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

// Create axios instance
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    // Only handle 401 (Unauthorized) for logout, not 500 (Internal Server Error)
    if (error.response?.status === 401) {
      // Unauthorized - clear token and redirect to login
      localStorage.removeItem('token');
      // Only redirect if not already on login/register page
      if (!window.location.pathname.includes('/login') && !window.location.pathname.includes('/register')) {
        window.location.href = '/login';
      }
    }
    // For other errors (500, 400, etc.), just reject the promise without redirecting
    return Promise.reject(error.response?.data || error);
  }
);

// Standard API response format
const formatResponse = (response) => {
  // Backend returns ApiResponse<T> with {success, data, message}
  if (response && typeof response === 'object') {
    if (response.success !== undefined) {
      return response;
    }
    // If response has data field, it's already formatted
    if (response.data !== undefined) {
      return response;
    }
  }
  // If it's a direct data object, wrap it
  return {
    success: true,
    data: response,
    message: '',
  };
};

// Auth API
export const authAPI = {
  register: async (userData) => {
    console.log('Sending registration request:', { ...userData, password: '***', password2: '***' });
    try {
      const response = await apiClient.post('/auth/register/', userData);
      console.log('Registration response:', response);
      const formatted = formatResponse(response);
      if (formatted.data?.token) {
        localStorage.setItem('token', formatted.data.token);
      }
      return formatted;
    } catch (error) {
      console.error('Registration error:', error);
      console.error('Error response:', error?.response?.data);
      throw error;
    }
  },

  login: async (credentials) => {
    const response = await apiClient.post('/auth/login/', credentials);
    const formatted = formatResponse(response);
    if (formatted.data?.token) {
      localStorage.setItem('token', formatted.data.token);
    }
    return formatted;
  },

  logout: async () => {
    localStorage.removeItem('token');
    return { success: true };
  },

  me: async () => {
    try {
      const response = await apiClient.get('/auth/me/');
      // response is already {success, data, message} from interceptor
      if (response && response.success && response.data) {
        return response.data;
      }
      // If response doesn't have expected format, return null
      return null;
    } catch (error) {
      // If 401 or 500 (authentication null), user is not authenticated
      const status = error?.response?.status || error?.status;
      if (status === 401 || status === 500) {
        // Clear invalid token if exists
        localStorage.removeItem('token');
        return null;
      }
      // For other errors, return null instead of throwing
      console.error('Error fetching user:', error);
      return null;
    }
  },

  updateMe: async (userData) => {
    const response = await apiClient.put('/auth/me/', userData);
    const formatted = formatResponse(response);
    return formatted.data || formatted;
  },

  forgotPassword: async (email) => {
    const response = await apiClient.post('/auth/forgot-password/', { email });
    return formatResponse(response);
  },

  resetPassword: async (token, newPassword) => {
    const response = await apiClient.post('/auth/reset-password/', { token, newPassword });
    return formatResponse(response);
  },
};

// Entities API
const createEntityAPI = (endpoint) => ({
  list: async (orderBy) => {
    try {
      const params = orderBy ? { orderBy } : {};
      const response = await apiClient.get(`/${endpoint}/`, { params });
      const formatted = formatResponse(response);
      const data = formatted.data || formatted;
      return Array.isArray(data) ? data : [];
    } catch (error) {
      console.error(`Error fetching ${endpoint} list:`, error);
      return [];
    }
  },

  get: async (id) => {
    const response = await apiClient.get(`/${endpoint}/${id}/`);
    const formatted = formatResponse(response);
    return formatted.data;
  },

  create: async (data) => {
    try {
      const response = await apiClient.post(`/${endpoint}/`, data);
      // response is already the data from axios interceptor
      // If it's already an object (serializer.data), return it directly
      // If it's wrapped in {success, data, message}, extract data
      const formatted = formatResponse(response);
      return formatted.data || formatted;
    } catch (error) {
      console.error(`Error creating ${endpoint}:`, error);
      throw error;
    }
  },

  update: async (id, data) => {
    const response = await apiClient.put(`/${endpoint}/${id}/`, data);
    const formatted = formatResponse(response);
    return formatted.data;
  },

  delete: async (id) => {
    const response = await apiClient.delete(`/${endpoint}/${id}/`);
    return formatResponse(response);
  },

  filter: async (where = {}, orderBy, limit) => {
    try {
      const params = { ...where };
      if (orderBy) params.orderBy = orderBy;
      if (limit) params.limit = limit;
      const response = await apiClient.get(`/${endpoint}/filter/`, { params });
      const formatted = formatResponse(response);
      const data = formatted.data || formatted;
      return Array.isArray(data) ? data : [];
    } catch (error) {
      console.error(`Error filtering ${endpoint}:`, error);
      return [];
    }
  },
});

export const entitiesAPI = {
  User: createEntityAPI('users'),
  Project: createEntityAPI('projects'),
  Task: createEntityAPI('tasks'),
  Comment: createEntityAPI('comments'),
  TimeEntry: createEntityAPI('time-entries'),
  Notification: createEntityAPI('notifications'),
  Achievement: createEntityAPI('achievements'),
  Challenge: createEntityAPI('challenges'),
  ChallengeSubmission: createEntityAPI('challenge-submissions'),
};

// Map collection keys to entity names
const entityMap = {
  users: 'User',
  projects: 'Project',
  tasks: 'Task',
  comments: 'Comment',
  timeLogs: 'TimeEntry',
  timeEntries: 'TimeEntry',
  notifications: 'Notification',
  achievements: 'Achievement',
  challenges: 'Challenge',
  challengeSubmissions: 'ChallengeSubmission',
};

// Functions API
export const functionsAPI = {
  transitionTaskStatus: async ({ taskId, status }) => {
    const response = await apiClient.post('/functions/transition-task-status/', {
      taskId,
      status,
    });
    return formatResponse(response);
  },

  generateReport: async ({ user_id, language }) => {
    const response = await apiClient.post(
      '/functions/generate-report/',
      { user_id, language },
      { responseType: 'blob' }
    );
    return { data: response };
  },
};

// Reports API
export const reportsAPI = {
  getReports: async (projectId = null) => {
    const params = projectId ? { projectId } : {};
    const response = await apiClient.get('/reports/', { params });
    return formatResponse(response);
  },
  
  getUserReport: async (userId) => {
    const response = await apiClient.get(`/reports/user/${userId}/`);
    return formatResponse(response);
  },
};

// Task Logs API
export const taskLogsAPI = {
  getLogsByTask: async (taskId) => {
    const response = await apiClient.get(`/task-logs/task/${taskId}/`);
    return formatResponse(response);
  },
  
  getLogsByUser: async (userId) => {
    const response = await apiClient.get(`/task-logs/user/${userId}/`);
    return formatResponse(response);
  },
  
  getMyLogs: async () => {
    const response = await apiClient.get('/task-logs/my-logs/');
    return formatResponse(response);
  },
};

// Chatbot API
export const chatbotAPI = {
  sendMessage: async (message, context = {}) => {
    const response = await apiClient.post('/chatbot/message/', {
      message,
      context,
    });
    const formatted = formatResponse(response);
    return formatted.data || formatted;
  },

  getHistory: async (userId) => {
    const response = await apiClient.get(`/chatbot/history/${userId}/`);
    const formatted = formatResponse(response);
    return formatted.data || [];
  },
};

// Export default API object for backward compatibility
export default {
  auth: authAPI,
  entities: entitiesAPI,
  functions: functionsAPI,
  chatbot: chatbotAPI,
};

