from django.contrib import admin
from .models import Stop, Route, RouteStop, Bus, Schedule


class RouteStopInline(admin.TabularInline):
    model = RouteStop
    extra = 1


class RouteAdmin(admin.ModelAdmin):
    inlines = [RouteStopInline]


class BusAdmin(admin.ModelAdmin):
    list_display = ('name', 'plate_number', 'bus_type', 'total_seats')
    list_filter = ('bus_type',)


admin.site.register(Stop)
admin.site.register(Route, RouteAdmin)
admin.site.register(Bus, BusAdmin)
admin.site.register(Schedule)