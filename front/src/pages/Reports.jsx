import React, { useState } from "react";
import { flowboard } from "@/api/flowboardClient";
import { reportsAPI } from "@/api/apiService";
import { useQuery } from "@tanstack/react-query";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { TrendingUp, Clock, CheckCircle2, AlertTriangle, User } from "lucide-react";
import { useTranslation } from "@/components/common/TranslationProvider";

const COLORS = ['#3B82F6', '#8B5CF6', '#10B981', '#F59E0B', '#EF4444'];

export default function Reports() {
  const [selectedProject, setSelectedProject] = useState("all");
  
  const { data: user } = useQuery({
    queryKey: ['currentUser'],
    queryFn: () => flowboard.auth.me(),
  });

  const language = user?.language || 'fa';
  const { t } = useTranslation(language);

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

  const projectId = selectedProject === "all" ? null : selectedProject;

  const { data: reportsData, isLoading } = useQuery({
    queryKey: ['reports', projectId],
    queryFn: () => reportsAPI.getReports(projectId),
    select: (response) => response.data || {},
  });

  const statusDistribution = reportsData?.statusDistribution || {};
  const priorityDistribution = reportsData?.priorityDistribution || {};
  const projectStats = reportsData?.projectStats || [];
  const userTimeTracking = reportsData?.userTimeTracking || [];
  const totalTasks = reportsData?.totalTasks || 0;
  const completedTasks = reportsData?.completedTasks || 0;
  const completionRate = reportsData?.completionRate || 0;
  const totalHours = reportsData?.totalHours || 0;
  const estimatedHours = reportsData?.estimatedHours || 0;

  // Ensure projects is always an array
  const projectsArray = Array.isArray(projects) ? projects : [];

  const statusData = [
    { name: 'انجام نشده', value: statusDistribution.TODO || 0 },
    { name: 'در حال انجام', value: statusDistribution.IN_PROGRESS || 0 },
    { name: 'در بررسی', value: statusDistribution.IN_REVIEW || 0 },
    { name: 'مسدود', value: statusDistribution.BLOCKED || 0 },
    { name: 'انجام شده', value: statusDistribution.DONE || 0 },
  ].filter(item => item.value > 0);

  const priorityData = [
    { name: 'کم', value: priorityDistribution.LOW || 0 },
    { name: 'متوسط', value: priorityDistribution.MEDIUM || 0 },
    { name: 'زیاد', value: priorityDistribution.HIGH || 0 },
    { name: 'بحرانی', value: priorityDistribution.CRITICAL || 0 },
  ];

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-3 border border-gray-200 rounded-lg shadow-lg">
          <p className="text-sm font-semibold">{payload[0].name}</p>
          <p className="text-sm text-gray-600">تعداد: {payload[0].value}</p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="p-6 space-y-6">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold text-slate-900">گزارش‌ها و آمار</h1>
          <p className="text-slate-600 mt-1">تحلیل عملکرد پروژه‌ها</p>
        </div>
        
        <Select value={selectedProject} onValueChange={setSelectedProject}>
          <SelectTrigger className="w-64">
            <SelectValue placeholder="انتخاب پروژه" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">همه پروژه‌ها</SelectItem>
            {projectsArray.map(project => (
              <SelectItem key={project.id} value={project.id}>
                {project.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card className="border-slate-200 bg-white">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="text-sm font-medium text-slate-600">
                نرخ تکمیل
              </CardTitle>
              <TrendingUp className="w-5 h-5 text-blue-600" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-slate-900">{completionRate}%</div>
          </CardContent>
        </Card>

        <Card className="border-slate-200 bg-white">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="text-sm font-medium text-slate-600">
                کل وظایف
              </CardTitle>
              <CheckCircle2 className="w-5 h-5 text-green-600" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-slate-900">{totalTasks}</div>
          </CardContent>
        </Card>

        <Card className="border-slate-200 bg-white">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="text-sm font-medium text-slate-600">
                زمان ثبت شده
              </CardTitle>
              <Clock className="w-5 h-5 text-purple-600" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-slate-900">{totalHours.toFixed(1)}h</div>
          </CardContent>
        </Card>

        <Card className="border-slate-200 bg-white">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="text-sm font-medium text-slate-600">
                زمان تخمینی
              </CardTitle>
              <AlertTriangle className="w-5 h-5 text-orange-600" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-slate-900">{estimatedHours.toFixed(1)}h</div>
          </CardContent>
        </Card>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <Card className="border-slate-200 bg-white">
          <CardHeader>
            <CardTitle>توزیع وضعیت وظایف</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={statusData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {statusData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip content={<CustomTooltip />} />
                <Legend 
                  verticalAlign="bottom" 
                  height={36}
                  iconType="circle"
                  wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }}
                />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card className="border-slate-200 bg-white">
          <CardHeader>
            <CardTitle>توزیع اولویت</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={priorityData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                <XAxis 
                  dataKey="name" 
                  stroke="#6b7280"
                  style={{ fontSize: '12px' }}
                />
                <YAxis 
                  stroke="#6b7280"
                  style={{ fontSize: '12px' }}
                />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="value" fill="#8B5CF6" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      <Card className="border-slate-200 bg-white">
        <CardHeader>
          <CardTitle>آمار پروژه‌ها</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={projectStats} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis 
                dataKey="name" 
                stroke="#6b7280"
                style={{ fontSize: '12px' }}
              />
              <YAxis 
                stroke="#6b7280"
                style={{ fontSize: '12px' }}
              />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'white', 
                  border: '1px solid #e5e7eb',
                  borderRadius: '8px',
                  fontSize: '12px'
                }}
              />
              <Legend 
                wrapperStyle={{ fontSize: '12px' }}
                iconType="square"
              />
              <Bar dataKey="total" fill="#3B82F6" name="کل وظایف" radius={[8, 8, 0, 0]} />
              <Bar dataKey="completed" fill="#10B981" name="تکمیل شده" radius={[8, 8, 0, 0]} />
              <Bar dataKey="progress" fill="#F59E0B" name="در حال انجام" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {/* User Time Tracking Section - Only for Admins */}
      {user?.role?.toUpperCase() === 'ADMIN' && userTimeTracking.length > 0 && (
        <Card className="border-slate-200 bg-white">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <User className="w-5 h-5" />
              {language === 'fa' ? 'گزارش زمان کار کاربران' : 'User Time Tracking Report'}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              {userTimeTracking.map((userData) => (
                <div key={userData.user_id} className="border rounded-lg p-4 space-y-3">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="font-semibold text-lg text-slate-900">{userData.user_name}</h3>
                      <p className="text-sm text-slate-600">{userData.user_email}</p>
                    </div>
                    <div className="text-right">
                      <div className="text-2xl font-bold text-blue-600">{userData.total_hours.toFixed(1)}h</div>
                      <p className="text-xs text-slate-500">
                        {language === 'fa' ? 'کل زمان کار' : 'Total Time'}
                      </p>
                    </div>
                  </div>
                  
                  <div className="grid grid-cols-3 gap-4 text-center">
                    <div>
                      <div className="text-lg font-semibold text-slate-900">{userData.total_tasks}</div>
                      <p className="text-xs text-slate-500">
                        {language === 'fa' ? 'کل وظایف' : 'Total Tasks'}
                      </p>
                    </div>
                    <div>
                      <div className="text-lg font-semibold text-green-600">{userData.completed_tasks}</div>
                      <p className="text-xs text-slate-500">
                        {language === 'fa' ? 'تکمیل شده' : 'Completed'}
                      </p>
                    </div>
                    <div>
                      <div className="text-lg font-semibold text-orange-600">
                        {userData.total_tasks > 0 
                          ? Math.round((userData.completed_tasks / userData.total_tasks) * 100) 
                          : 0}%
                      </div>
                      <p className="text-xs text-slate-500">
                        {language === 'fa' ? 'نرخ تکمیل' : 'Completion Rate'}
                      </p>
                    </div>
                  </div>

                  {userData.tasks && userData.tasks.length > 0 && (
                    <div className="mt-4">
                      <h4 className="text-sm font-semibold text-slate-700 mb-2">
                        {language === 'fa' ? 'جزئیات زمان کار روی وظایف:' : 'Time Spent on Tasks:'}
                      </h4>
                      <Table>
                        <TableHeader>
                          <TableRow>
                            <TableHead className="w-[50%]">
                              {language === 'fa' ? 'وظیفه' : 'Task'}
                            </TableHead>
                            <TableHead>
                              {language === 'fa' ? 'پروژه' : 'Project'}
                            </TableHead>
                            <TableHead className="text-right">
                              {language === 'fa' ? 'زمان (ساعت)' : 'Time (Hours)'}
                            </TableHead>
                          </TableRow>
                        </TableHeader>
                        <TableBody>
                          {userData.tasks.map((task, idx) => (
                            <TableRow key={idx}>
                              <TableCell className="font-medium">{task.task_title}</TableCell>
                              <TableCell className="text-slate-600">{task.project_name || '-'}</TableCell>
                              <TableCell className="text-right font-semibold text-blue-600">
                                {task.hours.toFixed(1)}h
                              </TableCell>
                            </TableRow>
                          ))}
                        </TableBody>
                      </Table>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}