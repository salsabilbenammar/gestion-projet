from django import template

register = template.Library()

PROGRESS_CLASSES = {
    '0%': 'progress-dot--0',
    '25%': 'progress-dot--25',
    '50%': 'progress-dot--50',
    '75%': 'progress-dot--75',
    '100%': 'progress-dot--100',
}


@register.inclusion_tag('projects/_progress_icon.html')
def progress_icon(progress):
    return {
        'progress': progress,
        'css_class': PROGRESS_CLASSES.get(progress, 'progress-dot--0'),
    }
