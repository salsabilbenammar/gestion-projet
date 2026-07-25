SESSION_KEY = 'current_project_id'


def set_current_project(request, project):
    """Remember the active project for the whole workspace."""
    if project is None:
        request.session.pop(SESSION_KEY, None)
        return
    request.session[SESSION_KEY] = project.pk


def get_current_project(request):
    """Return the selected project from the session, or None."""
    project_id = request.session.get(SESSION_KEY)
    if not project_id or not request.user.is_authenticated:
        return None

    from .models import Project, ProjectStatus

    qs = Project.objects.select_related(
        'project_owner',
        'project_manager',
        'country',
        'work_location',
    )
    if not request.user.is_admin:
        qs = qs.filter(status=ProjectStatus.ACTIVE)

    project = qs.filter(pk=project_id).first()
    if project is None:
        request.session.pop(SESSION_KEY, None)
    return project


def current_project(request):
    """Template context: current_project for sidebar / topbar."""
    if not getattr(request, 'user', None) or not request.user.is_authenticated:
        return {'current_project': None}
    return {'current_project': get_current_project(request)}
