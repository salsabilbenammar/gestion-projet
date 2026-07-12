from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.shortcuts import redirect


class AdminRequiredMixin(LoginRequiredMixin):
    """Accès réservé aux comptes rôle Admin."""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not getattr(request.user, 'is_admin', False):
            messages.error(request, 'Accès réservé à l’administrateur.')
            return redirect('projects:project_list')
        return super().dispatch(request, *args, **kwargs)


class UserRequiredMixin(LoginRequiredMixin):
    """Utilisateur connecté (Admin ou User)."""
    pass
