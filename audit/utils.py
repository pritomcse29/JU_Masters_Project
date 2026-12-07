from .models import AuditLog


def log(action, request=None, user=None, detail=''):
    ip = None
    if request is not None:
        ip = request.META.get('REMOTE_ADDR')
        current = getattr(request, 'user', None)
        if user is None and current is not None and current.is_authenticated:
            user = current
    AuditLog.objects.create(action=action, user=user, detail=detail[:255], ip=ip)