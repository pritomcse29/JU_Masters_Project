from django.contrib import admin

from .models import AuditLog


class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'action', 'user', 'detail', 'ip')
    list_filter = ('action',)
    search_fields = ('detail', 'user__username')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(AuditLog, AuditLogAdmin)