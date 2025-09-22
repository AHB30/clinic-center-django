from django.contrib import admin
from django.utils.html import format_html
from .models import Appointment, Doctor, Service

def image_preview(obj, width=60, height=60, border_radius='50%'):
    if getattr(obj, 'image', None):
        return format_html(
            '<img src="{}" width="{}" height="{}" style="border-radius:{}; object-fit:cover;" />',
            obj.image.url, width, height, border_radius
        )
    return "-"
image_preview.short_description = 'Image'

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'service', 'doctor', 'date']
    list_filter = ['service', 'doctor', 'date']
    search_fields = ['first_name', 'last_name']
    list_select_related = ['service', 'doctor']  # performance improvement
    list_per_page = 25
    ordering = ['-date']

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['name', 'speciality', 'image_preview']
    filter_horizontal = ['services']
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        return image_preview(obj, width=60, height=60, border_radius='50%')

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'image_preview']
    search_fields = ['name']
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        return image_preview(obj, width=60, height=60, border_radius='8px')