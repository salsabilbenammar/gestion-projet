from .email_service import EmailService, email_service
from .project_notifications import notify_project_completed

__all__ = [
    'EmailService',
    'email_service',
    'notify_project_completed',
]
