import { Navigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { flowboard } from '@/api/flowboardClient';

export default function ProtectedRoute({ children }) {
  const { data: user, isLoading, error } = useQuery({
    queryKey: ['currentUser'],
    queryFn: async () => {
      try {
        const token = localStorage.getItem('token');
        if (!token) {
          return null;
        }
        const userData = await flowboard.auth.me();
        return userData;
      } catch (err) {
        console.error('Error fetching user:', err);
        localStorage.removeItem('token');
        return null;
      }
    },
    retry: false,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 via-purple-50 to-pink-50 dark:from-slate-900 dark:via-slate-800 dark:to-slate-900">
        <div className="flex flex-col items-center gap-4">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          <p className="text-gray-600 dark:text-gray-400">در حال بارگذاری...</p>
        </div>
      </div>
    );
  }

  if (error || !user) {
    return <Navigate to="/login" replace />;
  }

  return children;
}

