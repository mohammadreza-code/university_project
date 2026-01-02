import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardHeader, CardTitle, CardContent, CardDescription, CardFooter } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { authAPI } from "@/api/apiService";
import { useQueryClient } from "@tanstack/react-query";
import { useTranslation } from "@/components/common/TranslationProvider";
import { Loader2 } from "lucide-react";
import { toast } from "sonner";

export default function Register() {
  const [formData, setFormData] = useState({
    email: "",
    password: "",
    confirmPassword: "",
    fullName: "",
    role: "member",
  });
  const [isLoading, setIsLoading] = useState(false);
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { t, isRTL } = useTranslation('fa');

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (formData.password !== formData.confirmPassword) {
      toast.error(t('passwordMismatch') || 'رمز عبور و تأیید رمز عبور مطابقت ندارند');
      return;
    }

    if (formData.password.length < 6) {
      toast.error(t('passwordTooShort') || 'رمز عبور باید حداقل 6 کاراکتر باشد');
      return;
    }

    setIsLoading(true);

    // Prepare registration data
    const registrationData = {
      email: formData.email.trim(),
      password: formData.password,
      password2: formData.confirmPassword,
      full_name: formData.fullName.trim(),
      role: formData.role || 'member',
    };

    // Debug log
    console.log('Registration data being sent:', { ...registrationData, password: '***', password2: '***' });

    try {
      const response = await authAPI.register(registrationData);
      
      if (response.success) {
        // Response structure: {success: true, data: {token: "...", user: {...}}}
        if (response.data?.token) {
          queryClient.invalidateQueries({ queryKey: ['currentUser'] });
          toast.success(t('registerSuccess') || 'ثبت‌نام موفقیت‌آمیز بود');
          navigate("/");
        } else {
          toast.error(t('registerError') || 'خطا در ثبت‌نام - توکن دریافت نشد');
        }
      } else {
        // Handle validation errors from backend
        const errorMsg = typeof response.message === 'object' 
          ? Object.values(response.message).flat().join(', ') 
          : response.message || (t('registerError') || 'خطا در ثبت‌نام');
        toast.error(errorMsg);
      }
    } catch (error) {
      // Handle error response from axios
      const errorData = error?.response?.data || error?.data || error;
      let errorMessage = t('registerError') || 'خطا در ثبت‌نام';
      
      if (errorData?.message) {
        if (typeof errorData.message === 'object') {
          errorMessage = Object.values(errorData.message).flat().join(', ');
        } else {
          errorMessage = errorData.message;
        }
      } else if (error?.message) {
        errorMessage = error.message;
      }
      
      toast.error(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 via-purple-50 to-pink-50 dark:from-slate-900 dark:via-slate-800 dark:to-slate-900 p-4" dir={isRTL ? 'rtl' : 'ltr'}>
      <div className="absolute inset-0 bg-grid-slate-100 [mask-image:linear-gradient(0deg,white,rgba(255,255,255,0.6))] dark:bg-grid-slate-700/25 dark:[mask-image:linear-gradient(0deg,rgba(255,255,255,0.1),rgba(255,255,255,0.5))]"></div>
      <Card className="w-full max-w-md shadow-2xl border-0 bg-white/80 dark:bg-slate-800/80 backdrop-blur-sm">
        <CardHeader className="space-y-3 text-center pb-6">
          <div className="mx-auto w-16 h-16 bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl flex items-center justify-center shadow-lg mb-2">
            <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z" />
            </svg>
          </div>
          <CardTitle className="text-3xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">{t('register')}</CardTitle>
          <CardDescription className="text-base">
            {t('registerDescription') || 'برای ایجاد حساب کاربری جدید اطلاعات زیر را وارد کنید'}
          </CardDescription>
        </CardHeader>
        <form onSubmit={handleSubmit}>
          <CardContent className="space-y-5">
            <div className="space-y-2">
              <Label htmlFor="fullName" className="text-sm font-semibold text-gray-700 dark:text-gray-300">{t('fullName')}</Label>
              <Input
                id="fullName"
                type="text"
                placeholder={t('fullNamePlaceholder') || 'نام کامل'}
                value={formData.fullName}
                onChange={(e) => setFormData({ ...formData, fullName: e.target.value })}
                required
                disabled={isLoading}
                className="h-11 border-2 focus:border-blue-500 dark:bg-slate-700 dark:border-slate-600 dark:text-white"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="email" className="text-sm font-semibold text-gray-700 dark:text-gray-300">{t('email')}</Label>
              <Input
                id="email"
                type="email"
                placeholder="example@email.com"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                required
                disabled={isLoading}
                className="h-11 border-2 focus:border-blue-500 dark:bg-slate-700 dark:border-slate-600 dark:text-white"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="password" className="text-sm font-semibold text-gray-700 dark:text-gray-300">{t('password')}</Label>
              <Input
                id="password"
                type="password"
                placeholder="••••••••"
                value={formData.password}
                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                required
                disabled={isLoading}
                className="h-11 border-2 focus:border-blue-500 dark:bg-slate-700 dark:border-slate-600 dark:text-white"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="confirmPassword" className="text-sm font-semibold text-gray-700 dark:text-gray-300">{t('confirmPassword')}</Label>
              <Input
                id="confirmPassword"
                type="password"
                placeholder="••••••••"
                value={formData.confirmPassword}
                onChange={(e) => setFormData({ ...formData, confirmPassword: e.target.value })}
                required
                disabled={isLoading}
                className="h-11 border-2 focus:border-blue-500 dark:bg-slate-700 dark:border-slate-600 dark:text-white"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="role" className="text-sm font-semibold text-gray-700 dark:text-gray-300">
                {t('role') || 'نقش کاربری'}
              </Label>
              <Select
                value={formData.role}
                onValueChange={(value) => setFormData({ ...formData, role: value })}
                disabled={isLoading}
              >
                <SelectTrigger className="h-11 border-2 focus:border-blue-500 dark:bg-slate-700 dark:border-slate-600 dark:text-white">
                  <SelectValue placeholder={t('selectRole') || 'نقش کاربری را انتخاب کنید'} />
                </SelectTrigger>
                <SelectContent className="dark:bg-slate-800 dark:border-slate-700">
                  <SelectItem value="member" className="dark:text-white dark:focus:bg-slate-700">
                    {t('member') || 'عضو'}
                  </SelectItem>
                  <SelectItem value="admin" className="dark:text-white dark:focus:bg-slate-700">
                    {t('admin') || 'مدیر'}
                  </SelectItem>
                </SelectContent>
              </Select>
            </div>
          </CardContent>
          <CardFooter className="flex flex-col space-y-4 pt-2">
            <Button
              type="submit"
              className="w-full h-11 bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-white font-semibold shadow-lg hover:shadow-xl transition-all"
              disabled={isLoading}
            >
              {isLoading ? (
                <>
                  <Loader2 className={`w-4 h-4 ${isRTL ? 'ml-2' : 'mr-2'} animate-spin`} />
                  {t('loading')}
                </>
              ) : (
                t('register')
              )}
            </Button>
            <div className="text-sm text-center text-gray-600 dark:text-gray-400">
              {t('hasAccount') || 'قبلاً ثبت‌نام کرده‌اید؟'}{' '}
              <Link to="/login" className="text-blue-600 hover:text-blue-700 dark:text-blue-400 dark:hover:text-blue-300 font-semibold underline underline-offset-2">
                {t('login')}
              </Link>
            </div>
          </CardFooter>
        </form>
      </Card>
    </div>
  );
}

