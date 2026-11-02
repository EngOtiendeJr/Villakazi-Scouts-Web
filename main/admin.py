from django.contrib import admin
from django.db.models import Count, Q
from django.utils import timezone
from .models import Event, GalleryImage, Patrol, PatrolPhoto, PatrolMember, CrewLeader, LeadershipRecord, NewsItem

admin.site.site_header = 'Villakazi Rover Scouts'
admin.site.site_title = 'Villakazi Rover Scouts'
admin.site.index_title = 'Crew dashboard'

# The dashboard augments Django's normal index context, leaving its app/model
# permissions and changelist links intact.
_default_admin_index = admin.site.index

def _villakazi_admin_index(request, extra_context=None):
    from marketplace.models import Product, Service
    month_start = timezone.localdate().replace(day=1)
    month_points = []
    for offset in range(5, -1, -1):
        month_index = month_start.year * 12 + month_start.month - 1 - offset
        month_date = month_start.replace(year=month_index // 12, month=(month_index % 12) + 1)
        next_index = month_index + 1
        next_month = month_date.replace(year=next_index // 12, month=(next_index % 12) + 1)
        month_points.append({
            'label': month_date.strftime('%b'),
            'events': Event.objects.filter(date__gte=month_date, date__lt=next_month).count(),
            'news': NewsItem.objects.filter(created_at__date__gte=month_date, created_at__date__lt=next_month).count(),
        })
    active_patrol_names = [value for value, _label in Patrol.PATROL_CHOICES]
    patrol_rows = list(Patrol.objects.filter(name__in=active_patrol_names).annotate(
        member_count=Count('members', filter=Q(members__is_active=True))
    ).values('name', 'member_count'))
    max_members = max((row['member_count'] for row in patrol_rows), default=0)
    for row in patrol_rows:
        row['share'] = round(row['member_count'] * 100 / max_members) if max_members else 0
    now = timezone.localdate()
    upcoming_events = Event.objects.filter(date__gte=now)
    draft_count = NewsItem.objects.filter(is_published=False).count()
    events_without_images = upcoming_events.filter(Q(image='') | Q(image__isnull=True)).count()
    visible_active_scouts = PatrolMember.objects.filter(is_active=True, patrol__name__in=active_patrol_names).count()
    dashboard = {
        'dashboard_stats': [
            {'label': 'Upcoming events', 'value': upcoming_events.count(), 'icon': '✦', 'url': '/admin/main/event/'},
            {'label': 'Published stories', 'value': NewsItem.objects.filter(is_published=True).count(), 'icon': '▤', 'url': '/admin/main/newsitem/'},
            {'label': 'Active scouts', 'value': visible_active_scouts, 'icon': '♧', 'url': '/admin/main/patrolmember/'},
            {'label': 'Gallery moments', 'value': GalleryImage.objects.count(), 'icon': '▧', 'url': '/admin/main/galleryimage/'},
            {'label': 'Active crew leaders', 'value': CrewLeader.objects.filter(is_active=True).count(), 'icon': '★', 'url': '/admin/main/crewleader/'},
            {'label': 'Available products', 'value': Product.objects.filter(is_available=True).count(), 'icon': '◈', 'url': '/admin/marketplace/product/'},
        ],
        'dashboard_months': month_points,
        'dashboard_patrols': patrol_rows,
        'dashboard_recent_events': upcoming_events.order_by('date')[:4],
        'dashboard_news_draft_count': draft_count,
        'dashboard_events_without_images': events_without_images,
        'dashboard_unpublished_count': draft_count + events_without_images,
        'dashboard_active_services': Service.objects.filter(is_active=True).count(),
        'dashboard_recent_news': NewsItem.objects.order_by('-updated_at')[:4],
    }
    return _default_admin_index(request, {**(extra_context or {}), **dashboard})

admin.site.index = _villakazi_admin_index

# Register your models here.

class GalleryImageInline(admin.TabularInline):
    model = GalleryImage
    extra = 1
    fields = ('image', 'caption', 'category')

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'date', 'end_date', 'location', 'is_featured', 'created_at']
    list_filter = ['is_featured', 'date', 'end_date', 'created_at']
    search_fields = ['title', 'description', 'location']
    date_hierarchy = 'date'
    fieldsets = (
        ('Event Information', {
            'fields': ('title', 'description', 'date', 'end_date', 'location', 'is_featured')
        }),
        ('Image', {
            'fields': ('image',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']
    inlines = [GalleryImageInline]


@admin.register(NewsItem)
class NewsItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'published_at', 'is_published', 'is_featured', 'updated_at')
    list_filter = ('is_published', 'is_featured', 'category', 'published_at')
    search_fields = ('title', 'summary', 'content', 'author')
    list_editable = ('is_published', 'is_featured')
    date_hierarchy = 'published_at'
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Article', {'fields': ('title', 'category', 'summary', 'content', 'image', 'author')}),
        ('Publication', {'fields': ('published_at', 'is_published', 'is_featured')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )

@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ['event', 'caption', 'category', 'uploaded_at']
    list_filter = ['category', 'event', 'uploaded_at']
    search_fields = ['event__title', 'caption']

class PatrolMemberInline(admin.TabularInline):
    model = PatrolMember
    extra = 1
    fields = ('name', 'role', 'image', 'bio', 'is_active')

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'patrol':
            active_names = [value for value, _label in Patrol.PATROL_CHOICES]
            kwargs['queryset'] = Patrol.objects.filter(name__in=active_names)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

class PatrolPhotoInline(admin.TabularInline):
    model = PatrolPhoto
    extra = 2
    fields = ('image', 'caption')


@admin.register(Patrol)
class PatrolAdmin(admin.ModelAdmin):
    list_display = ['name', 'start_year', 'end_year', 'created_at']
    list_filter = ['start_year', 'end_year']
    search_fields = ['name', 'description', 'achievements']
    readonly_fields = ['created_at']
    fieldsets = (
        ('Patrol identity', {'fields': ('name', 'logo', 'description')}),
        ('History', {'fields': ('start_year', 'end_year', 'achievements')}),
        ('Record', {'fields': ('created_at',), 'classes': ('collapse',)}),
    )
    inlines = [PatrolPhotoInline]

    def get_inlines(self, request, obj=None):
        current_names = {value for value, _label in Patrol.PATROL_CHOICES}
        if obj and obj.name in current_names and not obj.end_year:
            return [PatrolPhotoInline, PatrolMemberInline]
        return [PatrolPhotoInline]

@admin.register(PatrolMember)
class PatrolMemberAdmin(admin.ModelAdmin):
    list_display = ['name', 'patrol', 'role', 'is_active', 'added_at']
    list_filter = ['patrol', 'role', 'is_active', 'added_at']
    search_fields = ['name', 'role', 'bio']
    list_editable = ['is_active']

    def get_queryset(self, request):
        active_names = [value for value, _label in Patrol.PATROL_CHOICES]
        return super().get_queryset(request).filter(patrol__name__in=active_names)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'patrol':
            active_names = [value for value, _label in Patrol.PATROL_CHOICES]
            kwargs['queryset'] = Patrol.objects.filter(name__in=active_names)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

@admin.register(CrewLeader)
class CrewLeaderAdmin(admin.ModelAdmin):
    list_display = ['name', 'position', 'email', 'is_active', 'updated_at']
    list_filter = ['is_active', 'position']
    search_fields = ['name', 'position', 'email']
    list_editable = ['is_active']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(LeadershipRecord)
class LeadershipRecordAdmin(admin.ModelAdmin):
    list_display = ['name', 'leadership_position', 'leadership_year', 'years_of_service']
    search_fields = ['name', 'leadership_position', 'leadership_year', 'achievements', 'bio']
    ordering = ['id']
    fieldsets = (
        ('Leader details', {'fields': ('image', 'name', 'leadership_position')}),
        ('Service', {'fields': ('leadership_year', 'years_of_service', 'achievements')}),
        ('Biography', {'fields': ('bio',)}),
    )
