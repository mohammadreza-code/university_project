// API Client - Uses real API service when available, falls back to mock in development
import apiService from './apiService';

// Check if we should use mock (development mode without backend)
// Always use real API if VITE_API_BASE_URL is set
const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true' && !import.meta.env.VITE_API_BASE_URL;

// Local mock implementation for development
const generateId = () => Math.random().toString(36).slice(2) + Date.now().toString(36);
const delay = (ms = 200) => new Promise((resolve) => setTimeout(resolve, ms));

const db = {
  users: [
    {
      id: "u_demo",
      full_name: "Demo User",
      email: "demo@example.com",
      language: "fa",
      theme: "light",
      role: "admin",
      total_points: 120,
      rank: "gold",
      job_role: "Product Manager",
      avatar_url: "",
      notifications_enabled: true,
      sound_enabled: true,
    },
    {
      id: "u_member_1",
      full_name: "علی احمدی",
      email: "ali@example.com",
      language: "fa",
      theme: "light",
      role: "member",
      total_points: 85,
      rank: "silver",
      job_role: "Frontend Developer",
      avatar_url: "",
      notifications_enabled: true,
      sound_enabled: true,
    },
    {
      id: "u_member_2",
      full_name: "سارا محمدی",
      email: "sara@example.com",
      language: "fa",
      theme: "dark",
      role: "member",
      total_points: 95,
      rank: "silver",
      job_role: "Backend Developer",
      avatar_url: "",
      notifications_enabled: true,
      sound_enabled: true,
    },
  ],
  projects: [
    {
      id: "p_demo_1",
      name: "پروژه توسعه Frontend",
      description: "توسعه رابط کاربری با React و TypeScript برای سیستم مدیریت پروژه",
      color: "#3B82F6",
      status: "active",
      created_at: new Date(Date.now() - 10 * 24 * 60 * 60 * 1000).toISOString(),
      updated_at: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "p_demo_2",
      name: "پروژه Backend API",
      description: "توسعه RESTful API با Django و PostgreSQL برای مدیریت تسک‌ها و پروژه‌ها",
      color: "#10B981",
      status: "active",
      created_at: new Date(Date.now() - 8 * 24 * 60 * 60 * 1000).toISOString(),
      updated_at: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "p_demo_3",
      name: "پروژه Mobile App",
      description: "توسعه اپلیکیشن موبایل با React Native برای iOS و Android",
      color: "#F59E0B",
      status: "active",
      created_at: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000).toISOString(),
      updated_at: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "p_demo_4",
      name: "پروژه DevOps & Deployment",
      description: "راه‌اندازی CI/CD pipeline و استقرار در cloud",
      color: "#8B5CF6",
      status: "active",
      created_at: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000).toISOString(),
      updated_at: new Date().toISOString(),
    },
  ],
  tasks: [
    {
      id: "t_demo_1",
      title: "Setup React Project",
      description: "ایجاد پروژه React با Vite و پیکربندی TypeScript",
      status: "done",
      priority: "high",
      project_id: "p_demo_1",
      deadline: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000).toISOString(),
      estimate_hours: 4,
      labels: ["setup", "frontend"],
      checklist: [
        { text: "Install dependencies", checked: true },
        { text: "Configure TypeScript", checked: true }
      ],
      assignee_id: "u_member_1",
      created_by: "u_demo",
      updated_date: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000).toISOString(),
      created_at: new Date(Date.now() - 10 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "t_demo_2",
      title: "Design UI Components",
      description: "ایجاد کتابخانه کامپوننت‌های قابل استفاده مجدد",
      status: "in_progress",
      priority: "high",
      project_id: "p_demo_1",
      deadline: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000).toISOString(),
      estimate_hours: 8,
      labels: ["design", "components"],
      checklist: [
        { text: "Button component", checked: true },
        { text: "Input component", checked: false },
        { text: "Card component", checked: false }
      ],
      assignee_id: "u_member_1",
      created_by: "u_demo",
      updated_date: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
      created_at: new Date(Date.now() - 8 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "t_demo_3",
      title: "Implement Authentication",
      description: "افزودن قابلیت ورود و ثبت‌نام",
      status: "todo",
      priority: "medium",
      project_id: "p_demo_1",
      deadline: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString(),
      estimate_hours: 6,
      labels: ["auth", "security"],
      checklist: [
        { text: "Login form", checked: false },
        { text: "Register form", checked: false }
      ],
      assignee_id: "u_member_2",
      created_by: "u_demo",
      updated_date: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
      created_at: new Date(Date.now() - 6 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "t_demo_4",
      title: "Setup Django Project",
      description: "ایجاد پروژه Django و پیکربندی دیتابیس",
      status: "done",
      priority: "high",
      project_id: "p_demo_2",
      deadline: new Date(Date.now() - 10 * 24 * 60 * 60 * 1000).toISOString(),
      estimate_hours: 3,
      labels: ["setup", "backend"],
      checklist: [
        { text: "Install Django", checked: true },
        { text: "Configure database", checked: true }
      ],
      assignee_id: "u_member_2",
      created_by: "u_demo",
      updated_date: new Date(Date.now() - 10 * 24 * 60 * 60 * 1000).toISOString(),
      created_at: new Date(Date.now() - 12 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "t_demo_5",
      title: "Create REST API Endpoints",
      description: "پیاده‌سازی عملیات CRUD برای پروژه‌ها و تسک‌ها",
      status: "in_progress",
      priority: "high",
      project_id: "p_demo_2",
      deadline: new Date(Date.now() + 5 * 24 * 60 * 60 * 1000).toISOString(),
      estimate_hours: 12,
      labels: ["api", "rest"],
      checklist: [
        { text: "Project endpoints", checked: true },
        { text: "Task endpoints", checked: false }
      ],
      assignee_id: "u_member_2",
      created_by: "u_demo",
      updated_date: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
      created_at: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "t_demo_6",
      title: "Add Authentication Middleware",
      description: "پیاده‌سازی احراز هویت JWT برای API",
      status: "todo",
      priority: "medium",
      project_id: "p_demo_2",
      deadline: new Date(Date.now() + 8 * 24 * 60 * 60 * 1000).toISOString(),
      estimate_hours: 5,
      labels: ["auth", "jwt"],
      checklist: [
        { text: "Token generation", checked: false },
        { text: "Token validation", checked: false }
      ],
      assignee_id: "u_member_1",
      created_by: "u_demo",
      updated_date: new Date().toISOString(),
      created_at: new Date(Date.now() - 4 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "t_demo_7",
      title: "Setup React Native Project",
      description: "ایجاد ساختار پروژه React Native",
      status: "todo",
      priority: "medium",
      project_id: "p_demo_3",
      deadline: new Date(Date.now() + 10 * 24 * 60 * 60 * 1000).toISOString(),
      estimate_hours: 4,
      labels: ["mobile", "setup"],
      checklist: [
        { text: "Install React Native CLI", checked: false }
      ],
      assignee_id: "u_member_1",
      created_by: "u_demo",
      updated_date: new Date().toISOString(),
      created_at: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "t_demo_8",
      title: "Design Mobile UI",
      description: "ایجاد طراحی UI/UX برای اپلیکیشن موبایل",
      status: "in_progress",
      priority: "high",
      project_id: "p_demo_3",
      deadline: new Date(Date.now() + 6 * 24 * 60 * 60 * 1000).toISOString(),
      estimate_hours: 10,
      labels: ["design", "mobile"],
      checklist: [
        { text: "Home screen", checked: true },
        { text: "Profile screen", checked: false }
      ],
      assignee_id: "u_member_2",
      created_by: "u_demo",
      updated_date: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
      created_at: new Date(Date.now() - 4 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "t_demo_9",
      title: "Setup CI/CD Pipeline",
      description: "راه‌اندازی pipeline برای تست و استقرار خودکار",
      status: "todo",
      priority: "high",
      project_id: "p_demo_4",
      deadline: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString(),
      estimate_hours: 8,
      labels: ["devops", "ci-cd"],
      checklist: [
        { text: "Configure GitHub Actions", checked: false },
        { text: "Setup automated tests", checked: false }
      ],
      assignee_id: "u_member_1",
      created_by: "u_demo",
      updated_date: new Date().toISOString(),
      created_at: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "t_demo_10",
      title: "Cloud Deployment",
      description: "استقرار اپلیکیشن در cloud (AWS/Azure)",
      status: "blocked",
      priority: "medium",
      project_id: "p_demo_4",
      deadline: new Date(Date.now() + 12 * 24 * 60 * 60 * 1000).toISOString(),
      estimate_hours: 6,
      labels: ["deployment", "cloud"],
      checklist: [
        { text: "Setup cloud account", checked: false },
        { text: "Configure infrastructure", checked: false }
      ],
      assignee_id: "u_member_2",
      created_by: "u_demo",
      updated_date: new Date().toISOString(),
      created_at: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
    },
  ],
  comments: [
    {
      id: "c_demo_1",
      task_id: "t_demo_1",
      user: {
        id: "u_member_1",
        full_name: "علی احمدی",
        email: "ali@example.com",
        avatar_url: ""
      },
      content: "پروژه React با موفقیت راه‌اندازی شد. همه dependencies نصب شده‌اند.",
      created_at: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000).toISOString(),
      created_date: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "c_demo_2",
      task_id: "t_demo_2",
      user: {
        id: "u_member_1",
        full_name: "علی احمدی",
        email: "ali@example.com",
        avatar_url: ""
      },
      content: "در حال کار روی کامپوننت Button هستم. تقریباً تمام شده است.",
      created_at: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
      created_date: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "c_demo_3",
      task_id: "t_demo_5",
      user: {
        id: "u_member_2",
        full_name: "سارا محمدی",
        email: "sara@example.com",
        avatar_url: ""
      },
      content: "Endpoint های پروژه کار می‌کنند. الان در حال کار روی endpoint های تسک هستم.",
      created_at: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
      created_date: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "c_demo_4",
      task_id: "t_demo_8",
      user: {
        id: "u_member_2",
        full_name: "سارا محمدی",
        email: "sara@example.com",
        avatar_url: ""
      },
      content: "طراحی صفحه اصلی موبایل تمام شده. الان روی صفحه پروفایل کار می‌کنم.",
      created_at: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
      created_date: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "c_demo_5",
      task_id: "t_demo_3",
      user: {
        id: "u_demo",
        full_name: "Demo User",
        email: "demo@example.com",
        avatar_url: ""
      },
      content: "لطفاً مطمئن شوید که authentication با JWT به درستی کار می‌کند.",
      created_at: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000).toISOString(),
      created_date: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000).toISOString(),
    },
  ],
  timeLogs: [],
  timeEntries: [
    {
      id: "te_demo_1",
      task_id: "t_demo_1",
      user: {
        id: "u_member_1",
        full_name: "علی احمدی"
      },
      hours: 4.0,
      description: "راه‌اندازی پروژه React و پیکربندی TypeScript",
      date: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
      created_at: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "te_demo_2",
      task_id: "t_demo_2",
      user: {
        id: "u_member_1",
        full_name: "علی احمدی"
      },
      hours: 3.5,
      description: "کار روی طراحی کامپوننت‌های UI",
      date: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
      created_at: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "te_demo_3",
      task_id: "t_demo_5",
      user: {
        id: "u_member_2",
        full_name: "سارا محمدی"
      },
      hours: 6.0,
      description: "پیاده‌سازی endpoint های CRUD برای پروژه‌ها",
      date: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
      created_at: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
    },
  ],
  notifications: [
    {
      id: "n_demo_1",
      user_id: "u_member_1",
      type: "task_assigned",
      title: "تسک جدید به شما اختصاص داده شد",
      message: "تسک 'Design UI Components' به شما اختصاص داده شد",
      read: false,
      related_task: "t_demo_2",
      created_at: new Date(Date.now() - 8 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "n_demo_2",
      user_id: "u_member_2",
      type: "comment_added",
      title: "کامنت جدید اضافه شد",
      message: "علی احمدی روی تسک 'Design UI Components' کامنت گذاشت",
      read: false,
      related_task: "t_demo_2",
      created_at: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
    },
  ],
  achievements: [
    {
      id: "a_demo_1",
      name: "اولین تسک",
      description: "اولین تسک خود را تکمیل کردید",
      icon: "🎯",
      points: 10,
      created_at: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000).toISOString(),
    },
  ],
  challenges: [
    {
      id: "ch_demo_1",
      title: "تکمیل 10 تسک در این هفته",
      description: "حداقل 10 تسک را تا پایان هفته تکمیل کنید تا امتیاز اضافی دریافت کنید",
      points: 100,
      start_date: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
      end_date: new Date(Date.now() + 5 * 24 * 60 * 60 * 1000).toISOString(),
      created_at: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
    },
    {
      id: "ch_demo_2",
      title: "بدون تسک معوق",
      description: "همه تسک‌های اختصاص داده شده را به‌روز نگه دارید و هیچ تسک معوقی نداشته باشید",
      points: 50,
      start_date: new Date().toISOString(),
      end_date: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString(),
      created_at: new Date().toISOString(),
    },
    {
      id: "ch_demo_3",
      title: "همکاری تیمی",
      description: "روی حداقل 5 تسک مختلف در این ماه کامنت بگذارید",
      points: 75,
      start_date: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000).toISOString(),
      end_date: new Date(Date.now() + 25 * 24 * 60 * 60 * 1000).toISOString(),
      created_at: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000).toISOString(),
    },
  ],
  challengeSubmissions: [],
};

const compareByOrder = (fieldWithDirection) => (a, b) => {
  if (!fieldWithDirection) return 0;
  const desc = fieldWithDirection.startsWith("-");
  const field = desc ? fieldWithDirection.slice(1) : fieldWithDirection;
  const av = a[field];
  const bv = b[field];
  if (av === bv) return 0;
  if (av == null) return 1;
  if (bv == null) return -1;
  if (av > bv) return desc ? -1 : 1;
  return desc ? 1 : -1;
};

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

const createStore = (collectionKey) => ({
  async list(orderBy) {
    if (!USE_MOCK) {
      try {
        const entityName = entityMap[collectionKey] || collectionKey.charAt(0).toUpperCase() + collectionKey.slice(1);
        return await apiService.entities[entityName].list(orderBy);
      } catch (e) {
        console.warn('API call failed, using mock:', e);
      }
    }
    await delay();
    const items = [...db[collectionKey]];
    if (orderBy) items.sort(compareByOrder(orderBy));
    return items;
  },

  async create(data) {
    if (!USE_MOCK) {
      try {
        const entityName = entityMap[collectionKey] || collectionKey.charAt(0).toUpperCase() + collectionKey.slice(1);
        return await apiService.entities[entityName].create(data);
      } catch (e) {
        console.warn('API call failed, using mock:', e);
      }
    }
    await delay();
    const item = { id: generateId(), ...data };
    db[collectionKey].unshift(item);
    return item;
  },

  async update(id, data) {
    if (!USE_MOCK) {
      try {
        const entityName = entityMap[collectionKey] || collectionKey.charAt(0).toUpperCase() + collectionKey.slice(1);
        return await apiService.entities[entityName].update(id, data);
      } catch (e) {
        console.warn('API call failed, using mock:', e);
      }
    }
    await delay();
    const items = db[collectionKey];
    const index = items.findIndex((x) => x.id === id);
    if (index === -1) return null;
    const updated = { ...items[index], ...data };
    items[index] = updated;
    return updated;
  },

  async delete(id) {
    if (!USE_MOCK) {
      try {
        const entityName = entityMap[collectionKey] || collectionKey.charAt(0).toUpperCase() + collectionKey.slice(1);
        return await apiService.entities[entityName].delete(id);
      } catch (e) {
        console.warn('API call failed, using mock:', e);
      }
    }
    await delay();
    db[collectionKey] = db[collectionKey].filter((x) => x.id !== id);
    return { success: true };
  },

  async filter(where = {}, orderBy, limit) {
    if (!USE_MOCK) {
      try {
        const entityName = entityMap[collectionKey] || collectionKey.charAt(0).toUpperCase() + collectionKey.slice(1);
        return await apiService.entities[entityName].filter(where, orderBy, limit);
      } catch (e) {
        console.warn('API call failed, using mock:', e);
      }
    }
    await delay();
    let items = db[collectionKey].filter((item) => {
      return Object.entries(where).every(([key, value]) => item[key] === value);
    });
    if (orderBy) items.sort(compareByOrder(orderBy));
    if (typeof limit === "number") items = items.slice(0, limit);
    return items;
  },
});

export const flowboard = {
  auth: {
    async me() {
      if (!USE_MOCK) {
        try {
          const response = await apiService.auth.me();
          // apiService.auth.me() already returns the user data or null
          return response;
        } catch (e) {
          console.warn('API call failed, using mock:', e);
          // Fall through to mock
        }
      }
      await delay();
      return db.users[0] || null;
    },

    async updateMe(data) {
      if (!USE_MOCK) {
        try {
          const response = await apiService.auth.updateMe(data);
          return response.data || response;
        } catch (e) {
          console.warn('API call failed, using mock:', e);
        }
      }
      await delay();
      if (!db.users[0]) return null;
      db.users[0] = { ...db.users[0], ...data };
      db.users = db.users.map((u) => (u.id === db.users[0].id ? db.users[0] : u));
      return db.users[0];
    },

    async logout() {
      if (!USE_MOCK) {
        try {
          return await apiService.auth.logout();
        } catch (e) {
          console.warn('API call failed, using mock:', e);
        }
      }
      await delay(50);
      return { success: true };
    },

    async list(orderBy) {
      const store = createStore("users");
      return store.list(orderBy);
    },
  },

  entities: {
    User: createStore("users"),
    Project: createStore("projects"),
    Task: createStore("tasks"),
    Comment: createStore("comments"),
    TimeLog: createStore("timeLogs"),
    TimeEntry: createStore("timeEntries"),
    Notification: createStore("notifications"),
    Achievement: createStore("achievements"),
    Challenge: createStore("challenges"),
    ChallengeSubmission: createStore("challengeSubmissions"),
  },

  integrations: {
    Core: {
      async InvokeLLM({ prompt }) {
        await delay(400);
        return (
          "این یک پاسخ نمایشی (mock) است تا برنامه بدون اتصال به FlowBoard کار کند.\n\n" +
          "خلاصه‌ای از پیام شما:\n" +
          (prompt || "").slice(0, 300)
        );
      },

      async UploadFile({ file }) {
        await delay(200);
        const file_url = file ? URL.createObjectURL(file) : "";
        return { file_url };
      },

      async SendEmail() {
        await delay(200);
        return { success: true };
      },

      async GenerateImage() {
        await delay(300);
        return { url: "https://via.placeholder.com/512x512.png?text=Mock+Image" };
      },

      async ExtractDataFromUploadedFile() {
        await delay(300);
        return { data: {}, success: true };
      },

      async CreateFileSignedUrl() {
        await delay(100);
        return { url: "https://example.com/mock-signed-url" };
      },

      async UploadPrivateFile({ file }) {
        await delay(200);
        const file_url = file ? URL.createObjectURL(file) : "";
        return { file_url };
      },
    },
  },

  functions: {
    async transitionTaskStatus({ taskId, status }) {
      if (!USE_MOCK) {
        try {
          return await apiService.functions.transitionTaskStatus({ taskId, status });
        } catch (e) {
          console.warn('API call failed, using mock:', e);
        }
      }
      await delay(150);
      if (!taskId) return { success: false };
      await flowboard.entities.Task.update(taskId, { status });
      return { success: true };
    },

    async generateReport({ user_id, language }) {
      if (!USE_MOCK) {
        try {
          return await apiService.functions.generateReport({ user_id, language });
        } catch (e) {
          console.warn('API call failed, using mock:', e);
        }
      }
      await delay(300);
      const text = `Mock report for user: ${user_id || "local-user"} (${language || "fa"})`;
      return { data: text };
    },

    async invoke(name, payload) {
      if (name === "generateReport") {
        return this.generateReport(payload || {});
      }
      await delay(200);
      return { data: `Mock function '${name}' executed locally.` };
    },
  },
};

