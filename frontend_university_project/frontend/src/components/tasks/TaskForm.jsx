import React, { useState } from "react";
import { flowboard } from "@/api/flowboardClient";
import { useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Checkbox } from "@/components/ui/checkbox";
import { Save, X } from "lucide-react";
import { useTranslation } from "@/components/common/TranslationProvider";

export default function TaskForm({ task, projects, onSubmit, onCancel, isLoading }) {
  const { data: user } = useQuery({
    queryKey: ['currentUser'],
    queryFn: () => flowboard.auth.me(),
  });

  const language = user?.language || 'fa';
  const { t } = useTranslation(language);

  const [formData, setFormData] = useState(task || {
    title: "",
    description: "",
    project_id: projects[0]?.id || "",
    priority: "medium",
    status: "todo",
    deadline: "",
    labels: [],
    estimate_hours: 0,
    assignedUserIds: []
  });

  const { data: users = [] } = useQuery({
    queryKey: ['users', 'all'],
    queryFn: async () => {
      // Fetch all users in the system for task assignment
      const allUsers = await flowboard.entities.User.list();
      if (!Array.isArray(allUsers)) return [];
      
      // Return all users - admin can assign to anyone
      return allUsers;
    },
    enabled: user?.role?.toUpperCase() === 'ADMIN' && !task, // Only fetch users for admin when creating new task
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    
    // Validation: Admin must select a project when creating a new task
    if (user?.role?.toUpperCase() === 'ADMIN' && !task) {
      if (!formData.project_id) {
        alert(language === 'fa' 
          ? 'لطفاً یک پروژه انتخاب کنید. اگر پروژه‌ای وجود ندارد، ابتدا به صفحه پروژه‌ها بروید و پروژه جدیدی ایجاد کنید.' 
          : 'Please select a project. If no projects exist, please go to Projects page and create a new project first.');
        return;
      }
      // Validation: Admin must select at least one user when creating a new task
      if (!formData.assignedUserIds || formData.assignedUserIds.length === 0) {
        alert(language === 'fa' 
          ? 'لطفاً حداقل یک کاربر را انتخاب کنید (می‌توانید خودتان را انتخاب کنید)' 
          : 'Please select at least one user (you can select yourself)');
        return;
      }
    }
    
    // Format data for backend
    const submitData = { ...formData };
    // Convert project_id to projectId for backend
    if (submitData.project_id) {
      submitData.projectId = submitData.project_id;
      delete submitData.project_id;
    }
    // Convert estimate_hours to estimateHours for backend
    if (submitData.estimate_hours !== undefined) {
      submitData.estimateHours = submitData.estimate_hours;
      delete submitData.estimate_hours;
    }
    // Convert deadline to ISO string if it exists
    if (submitData.deadline) {
      submitData.deadline = new Date(submitData.deadline).toISOString();
    }
    // For single assignee, use assignee_id instead of assignedUserIds
    if (submitData.assignedUserIds && Array.isArray(submitData.assignedUserIds) && submitData.assignedUserIds.length > 0) {
      // Use first user as assignee (backend supports single assignee)
      submitData.assignee_id = submitData.assignedUserIds[0];
      delete submitData.assignedUserIds;
    } else if (submitData.assignedUserIds && !Array.isArray(submitData.assignedUserIds)) {
      delete submitData.assignedUserIds;
    }
    onSubmit(submitData);
  };

  const handleUserToggle = (userId) => {
    const currentIds = formData.assignedUserIds || [];
    const newIds = currentIds.includes(userId)
      ? currentIds.filter(id => id !== userId)
      : [...currentIds, userId];
    setFormData({ ...formData, assignedUserIds: newIds });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="space-y-2">
        <Label htmlFor="title">{t('taskTitle')} *</Label>
        <Input
          id="title"
          value={formData.title}
          onChange={(e) => setFormData({ ...formData, title: e.target.value })}
          placeholder={t('taskTitlePlaceholder')}
          required
          className="dark:bg-slate-700 dark:border-slate-600 dark:text-white"
        />
      </div>

      <div className="space-y-2">
        <Label htmlFor="description">{t('taskDescription')}</Label>
        <Textarea
          id="description"
          value={formData.description}
          onChange={(e) => setFormData({ ...formData, description: e.target.value })}
          placeholder={t('taskDescriptionPlaceholder')}
          rows={4}
          className="dark:bg-slate-700 dark:border-slate-600 dark:text-white"
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="space-y-2">
          <Label htmlFor="project">{t('project')} *</Label>
          {projects && projects.length > 0 ? (
            <Select
              value={formData.project_id ? String(formData.project_id) : ""}
              onValueChange={(value) => setFormData({ ...formData, project_id: value })}
            >
              <SelectTrigger className="dark:bg-slate-700 dark:border-slate-600 dark:text-white">
                <SelectValue placeholder={t('selectProject')} />
              </SelectTrigger>
              <SelectContent className="dark:bg-slate-800">
                {projects.map((project) => (
                  <SelectItem key={project.id} value={String(project.id)} className="dark:text-white">
                    {project.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          ) : (
            <div className="p-3 bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 rounded-lg">
              <p className="text-sm text-yellow-800 dark:text-yellow-200">
                {language === 'fa' 
                  ? '⚠️ ابتدا باید یک پروژه ایجاد کنید. لطفاً به صفحه پروژه‌ها بروید و پروژه جدیدی ایجاد کنید.' 
                  : '⚠️ You need to create a project first. Please go to Projects page and create a new project.'}
              </p>
            </div>
          )}
        </div>

        <div className="space-y-2">
          <Label htmlFor="priority">{t('priority')}</Label>
          <Select
            value={formData.priority}
            onValueChange={(value) => setFormData({ ...formData, priority: value })}
          >
            <SelectTrigger className="dark:bg-slate-700 dark:border-slate-600 dark:text-white">
              <SelectValue />
            </SelectTrigger>
            <SelectContent className="dark:bg-slate-800">
              <SelectItem value="low" className="dark:text-white">{t('low')}</SelectItem>
              <SelectItem value="medium" className="dark:text-white">{t('medium')}</SelectItem>
              <SelectItem value="high" className="dark:text-white">{t('high')}</SelectItem>
              <SelectItem value="critical" className="dark:text-white">{t('critical')}</SelectItem>
            </SelectContent>
          </Select>
        </div>

        <div className="space-y-2">
          <Label htmlFor="status">{t('status')}</Label>
          <Select
            value={formData.status}
            onValueChange={(value) => setFormData({ ...formData, status: value })}
          >
            <SelectTrigger className="dark:bg-slate-700 dark:border-slate-600 dark:text-white">
              <SelectValue />
            </SelectTrigger>
            <SelectContent className="dark:bg-slate-800">
              <SelectItem value="todo" className="dark:text-white">{t('todo')}</SelectItem>
              <SelectItem value="in_progress" className="dark:text-white">{t('in_progress')}</SelectItem>
              <SelectItem value="in_review" className="dark:text-white">{t('in_review')}</SelectItem>
              <SelectItem value="blocked" className="dark:text-white">{t('blocked')}</SelectItem>
              <SelectItem value="done" className="dark:text-white">{t('done')}</SelectItem>
            </SelectContent>
          </Select>
        </div>

        <div className="space-y-2">
          <Label htmlFor="deadline">{t('deadlineLabel')}</Label>
          <Input
            id="deadline"
            type="datetime-local"
            value={formData.deadline}
            onChange={(e) => setFormData({ ...formData, deadline: e.target.value })}
            className="dark:bg-slate-700 dark:border-slate-600 dark:text-white"
          />
        </div>
      </div>

      <div className="space-y-2">
        <Label htmlFor="estimate">{t('estimateHours')}</Label>
        <Input
          id="estimate"
          type="number"
          min="0"
          step="0.5"
          value={formData.estimate_hours}
          onChange={(e) => setFormData({ ...formData, estimate_hours: parseFloat(e.target.value) })}
          className="dark:bg-slate-700 dark:border-slate-600 dark:text-white"
        />
      </div>

      {user?.role?.toUpperCase() === 'ADMIN' && !task && (
        <div className="space-y-2">
          <Label>{t('assignToUsers') || (language === 'fa' ? 'اختصاص به کاربران' : 'Assign to Users')} *</Label>
          <div className="border rounded-lg p-4 dark:border-slate-600 max-h-48 overflow-y-auto space-y-2">
            {users.length === 0 ? (
              <p className="text-sm text-gray-500 dark:text-gray-400">
                {language === 'fa' ? 'در حال بارگذاری کاربران...' : 'Loading users...'}
              </p>
            ) : (
              users.map((u) => (
                <div key={u.id} className="flex items-center space-x-2 space-x-reverse">
                  <Checkbox
                    id={`user-${u.id}`}
                    checked={(formData.assignedUserIds || []).includes(u.id)}
                    onCheckedChange={() => handleUserToggle(u.id)}
                  />
                  <Label
                    htmlFor={`user-${u.id}`}
                    className="text-sm font-normal cursor-pointer flex-1"
                  >
                    {u.full_name || u.email}
                    {u.id === user?.id && (
                      <span className="ml-2 text-xs text-blue-500">
                        ({language === 'fa' ? 'خودم' : 'Me'})
                      </span>
                    )}
                    {u.role?.toUpperCase() === 'ADMIN' && u.id !== user?.id && (
                      <span className="ml-2 text-xs text-blue-500">({u.role})</span>
                    )}
                  </Label>
                </div>
              ))
            )}
          </div>
          {(!formData.assignedUserIds || formData.assignedUserIds.length === 0) && (
            <p className="text-xs text-red-500">
              {language === 'fa' ? 'حداقل یک کاربر باید انتخاب شود' : 'At least one user must be selected'}
            </p>
          )}
        </div>
      )}

      <div className={`flex ${language === 'fa' ? 'justify-start' : 'justify-end'} gap-3 pt-4 border-t dark:border-slate-700`}>
        <Button
          type="button"
          variant="outline"
          onClick={onCancel}
          disabled={isLoading}
          className="dark:bg-slate-700 dark:border-slate-600 dark:text-white"
        >
          <X className={`w-4 h-4 ${language === 'fa' ? 'ml-2' : 'mr-2'}`} />
          {t('cancel')}
        </Button>
        <Button
          type="submit"
          disabled={isLoading}
          className="bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700"
        >
          <Save className={`w-4 h-4 ${language === 'fa' ? 'ml-2' : 'mr-2'}`} />
          {task ? t('update') : t('create')}
        </Button>
      </div>
    </form>
  );
}
