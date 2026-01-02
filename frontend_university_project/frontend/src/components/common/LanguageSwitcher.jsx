import React from "react";
import { flowboard } from "@/api/flowboardClient";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Globe } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

export default function LanguageSwitcher() {
  const queryClient = useQueryClient();
  
  const { data: user } = useQuery({
    queryKey: ['currentUser'],
    queryFn: () => flowboard.auth.me(),
  });

  const updateLanguageMutation = useMutation({
    mutationFn: (language) => flowboard.auth.updateMe({ language }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['currentUser'] });
      window.location.reload();
    },
  });

  const currentLanguage = user?.language || 'fa';

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon">
          <Globe className="w-5 h-5" />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        <DropdownMenuItem 
          onClick={() => updateLanguageMutation.mutate('fa')}
          className={currentLanguage === 'fa' ? 'bg-blue-50 dark:bg-blue-900/20' : ''}
        >
          🇮🇷 فارسی
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}