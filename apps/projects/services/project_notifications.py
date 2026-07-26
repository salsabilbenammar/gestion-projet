import logging

from apps.projects.models import ProjectStatus

from .email_service import email_service

logger = logging.getLogger(__name__)


def notify_project_completed(project, previous_status: str) -> None:
    """
    Send completion emails when a project transitions to Archived (Achevé).

    Emails are sent only once, on the status change, and only to project members.
    Failures are logged and never block the project update.
    """
    if previous_status == ProjectStatus.ARCHIVED:
        return
    if project.status != ProjectStatus.ARCHIVED:
        return

    try:
        email_service.send_project_completed_notifications(project)
    except Exception:
        logger.exception(
            'Unexpected error while notifying project completion for project %s.',
            project.pk,
        )
