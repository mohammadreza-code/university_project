import React, { useState } from "react";
import { flowboard } from "@/api/flowboardClient";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Plus, List, Grid } from "lucide-react";
import TaskCard from "../components/tasks/TaskCard";
import FilterBar from "../components/tasks/FilterBar";
import { useTranslation } from "@/components/common/TranslationProvider";

export default function MyTasks() {
  const [filters, setFilters] = useState({
    search: "",
    status: "all",
    priority: "all",
    project: "all"
  });
  const [viewMode, setViewMode] = useState("grid");

  const queryClient = useQueryClient();

  const { data: user } = useQuery({
    queryKey: ['currentUser'],
    queryFn: () => flowboard.auth.me(),
  });

  const language = user?.language || 'fa';
  const { t } = useTranslation(language);

  // Fetch only assigned tasks for the current user
  const { data: tasks = [], isLoading } = useQuery({
    queryKey: ['tasks', user?.id],
    queryFn: async () => {
      try {
        const result = await flowboard.entities.Task.list('-updated_at');
        return Array.isArray(result) ? result : [];
      } catch (error) {
        console.error('Error fetching tasks:', error);
        return [];
      }
    },
    enabled: !!user?.id,
  });

  const { data: projects = [] } = useQuery({
    queryKey: ['projects'],
    queryFn: async () => {
      try {
        const result = await flowboard.entities.Project.list();
        return Array.isArray(result) ? result : [];
      } catch (error) {
        console.error('Error fetching projects:', error);
        return [];
      }
    },
  });

  const updateTaskMutation = useMutation({
    mutationFn: ({ id, data }) => flowboard.entities.Task.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] });
    },
  });

  // Ensure arrays are always arrays
  const tasksArray = Array.isArray(tasks) ? tasks : [];
  const projectsArray = Array.isArray(projects) ? projects : [];

  const filteredTasks = tasksArray.filter(task => {
    if (filters.search && !task.title.toLowerCase().includes(filters.search.toLowerCase())) {
      return false;
    }
    if (filters.status !== "all" && task.status !== filters.status) {
      return false;
    }
    if (filters.priority !== "all" && task.priority !== filters.priority) {
      return false;
    }
    if (filters.project !== "all" && task.project_id !== filters.project) {
      return false;
    }
    return true;
  });

  return (
    <div className="p-6 space-y-6">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold text-slate-900 dark:text-white">{t('myTasks')}</h1>
          <p className="text-slate-600 dark:text-gray-400 mt-1">
            {filteredTasks.length} {t('tasksFound')}
          </p>
        </div>
        
        <div className="flex gap-3">
          <div className="flex gap-1 bg-white dark:bg-slate-800 rounded-lg border border-slate-200 dark:border-slate-700 p-1">
            <Button
              variant={viewMode === "grid" ? "default" : "ghost"}
              size="sm"
              onClick={() => setViewMode("grid")}
            >
              <Grid className="w-4 h-4" />
            </Button>
            <Button
              variant={viewMode === "list" ? "default" : "ghost"}
              size="sm"
              onClick={() => setViewMode("list")}
            >
              <List className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </div>

      <FilterBar 
        filters={filters} 
        setFilters={setFilters} 
        projects={projectsArray}
      />

      {isLoading ? (
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
        </div>
      ) : (
        <div className={`grid gap-4 ${
          viewMode === "grid" 
            ? "grid-cols-1 md:grid-cols-2 lg:grid-cols-3" 
            : "grid-cols-1"
        }`}>
          {filteredTasks.map(task => (
            <TaskCard key={task.id} task={task} />
          ))}
        </div>
      )}

      {!isLoading && filteredTasks.length === 0 && (
        <div className="text-center py-12">
          <div className="w-24 h-24 bg-slate-100 dark:bg-slate-800 rounded-full flex items-center justify-center mx-auto mb-4">
            <List className="w-12 h-12 text-slate-400" />
          </div>
          <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">
            {t('noTasksFound')}
          </h3>
          <p className="text-slate-600 dark:text-gray-400 mb-4">
            {language === 'fa' 
              ? 'هیچ وظیفه‌ای به شما اختصاص داده نشده است' 
              : 'No tasks have been assigned to you yet'}
          </p>
        </div>
      )}
    </div>
  );
}

