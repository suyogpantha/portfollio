from django.contrib import admin

from .models import Education, Experience, Message, Profile, Project, Service, Skill


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('name', 'headline', 'email', 'available_for_hire', 'updated_at')
    readonly_fields = ('updated_at',)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'proficiency', 'order')
    list_filter = ('category',)
    list_editable = ('proficiency', 'order')
    search_fields = ('name',)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'featured', 'order', 'updated_at')
    list_filter = ('featured', 'category')
    list_editable = ('featured', 'order')
    search_fields = ('title', 'summary', 'technologies')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (None, {'fields': ('title', 'slug', 'summary', 'description', 'category')}),
        ('Details', {'fields': ('technologies', 'image', 'completed_on', 'featured', 'order')}),
        ('Links', {'fields': ('github_url', 'live_url')}),
        ('Dates', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ('role', 'company', 'start_date', 'end_date', 'current')
    list_filter = ('current',)
    search_fields = ('role', 'company')


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ('degree', 'school', 'start_date', 'end_date')
    search_fields = ('degree', 'school')


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'icon', 'order')
    list_editable = ('order',)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at', 'is_read')
    list_filter = ('is_read', 'created_at')
    list_editable = ('is_read',)
    search_fields = ('name', 'email', 'subject', 'body')
    readonly_fields = ('name', 'email', 'subject', 'body', 'created_at')
