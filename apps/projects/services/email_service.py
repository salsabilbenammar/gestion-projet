import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


class EmailService:
    """Send transactional emails for project lifecycle events."""

    def send_project_completed_notification(self, project, recipient) -> None:
        if not recipient.email:
            logger.warning(
                'Skipping project completed email: user %s has no email address.',
                recipient.pk,
            )
            return

        context = {
            'recipient': recipient,
            'project': project,
            'site_name': getattr(settings, 'PROJECT_HUB_NAME', 'LEONI Project Hub'),
        }
        subject = render_to_string(
            'emails/project_completed_subject.txt',
            context,
        ).strip()
        text_body = render_to_string('emails/project_completed.txt', context)
        html_body = render_to_string('emails/project_completed.html', context)

        message = EmailMultiAlternatives(
            subject=subject,
            body=text_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient.email],
        )
        message.attach_alternative(html_body, 'text/html')
        message.send(fail_silently=False)

    def send_project_completed_notifications(self, project) -> None:
        members = (
            project.members.filter(is_active=True)
            .exclude(email='')
            .distinct()
        )
        for member in members:
            try:
                self.send_project_completed_notification(project, member)
            except Exception:
                logger.exception(
                    'Failed to send project completed email to %s for project %s.',
                    member.email,
                    project.pk,
                )


email_service = EmailService()
