import logging
from django.shortcuts import render, get_object_or_404
from django.shortcuts import redirect
from django.contrib import messages
from django.conf import settings
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.http import Http404
from django.db.models import Count, Prefetch
from django.db.models import Q
from django.core.paginator import Paginator
from django.utils import timezone
from collections import OrderedDict
from .models import Event, GalleryImage, Patrol, PatrolPhoto, PatrolMember, CrewLeader, LeadershipRecord, NewsItem

# Create your views here.
logger = logging.getLogger(__name__)

def home(request):
    # Handle join requests via the request form
    if request.method == 'POST':
        applicant_name = request.POST.get('name', '').strip()
        applicant_email = request.POST.get('email', '').strip()
        applicant_contact = request.POST.get('contact', '').strip()
        motivation = request.POST.get('motivation', '')

        if not applicant_name or not applicant_email or not applicant_contact:
            messages.error(request, 'Please complete all required fields.')
            return redirect('home')

        try:
            validate_email(applicant_email)
        except ValidationError:
            messages.error(request, 'Please enter a valid email address.')
            return redirect('home')

        subject = f"Joining request from {applicant_name}"
        message = (
            f"Name: {applicant_name}\n"
            f"Email: {applicant_email}\n"
            f"Contact: {applicant_contact}\n\n"
            f"Motivation:\n{motivation}\n"
        )
        to = [getattr(settings, 'CREW_CONTACT_EMAIL', 'villakazijasiriscouts@gmail.com')]
        try:
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, to)
        except Exception:
            logger.exception('Unable to send crew joining request')
            messages.error(request, 'Your request could not be sent right now. Please try again later.')
            return redirect('home')
        messages.success(request, 'Request submitted. We will contact you soon.')
        return redirect('home')

    # Show the next three active or scheduled events entered in the admin.
    now = timezone.localdate()
    upcoming_events = Event.objects.filter(
        Q(end_date__gte=now) | Q(end_date__isnull=True, date__gte=now)
    ).order_by('date')[:3]
    crew_leaders = CrewLeader.objects.filter(is_active=True)[:6]
    context = {
        'upcoming_events': upcoming_events,
        'crew_leaders': crew_leaders,
    }
    return render(request, "home.html", context)

def about(request):
    return render(request, "about.html")

def contact(request):
    form_data = {}

    if request.method == 'POST':
        form_data = {
            'full_name': request.POST.get('full_name', '').strip(),
            'email': request.POST.get('email', '').strip(),
            'phone': request.POST.get('phone', '').strip(),
            'subject': request.POST.get('subject', '').strip(),
            'message': request.POST.get('message', '').strip(),
        }

        if not all(form_data[field] for field in ('full_name', 'email', 'subject', 'message')):
            messages.error(request, 'Please complete all required fields.')
        else:
            try:
                validate_email(form_data['email'])
            except ValidationError:
                messages.error(request, 'Please enter a valid email address.')
            else:
                email_body = (
                    f"Name: {form_data['full_name']}\n"
                    f"Email: {form_data['email']}\n"
                    f"Phone: {form_data['phone'] or 'Not provided'}\n\n"
                    f"Message:\n{form_data['message']}"
                )

                try:
                    send_mail(
                        subject=f"Contact form: {form_data['subject']}",
                        message=email_body,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[settings.CREW_CONTACT_EMAIL],
                        fail_silently=False,
                        reply_to=[form_data['email']],
                    )
                except Exception:
                    logger.exception('Unable to send contact form message')
                    messages.error(request, 'Your message could not be sent right now. Please try again later.')
                else:
                    messages.success(request, 'Your message has been sent. We will get back to you soon.')
                    return redirect('contact')

    return render(request, "contact.html", {'form_data': form_data})



def news(request):
    published_news = NewsItem.objects.filter(is_published=True, published_at__lte=timezone.now())
    featured_news = published_news.filter(is_featured=True)
    featured_item = featured_news.first()
    news_list = published_news.exclude(pk=featured_item.pk) if featured_item else published_news
    page_obj = Paginator(news_list, 9).get_page(request.GET.get('page'))
    return render(request, "news.html", {
        'featured_news': featured_news[:1],
        'news_list': page_obj.object_list,
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
    })


def news_detail(request, news_id):
    article = get_object_or_404(
        NewsItem,
        pk=news_id,
        is_published=True,
        published_at__lte=timezone.now(),
    )
    return render(request, 'news_detail.html', {'article': article})

def upcoming_events(request):
    now = timezone.localdate()
    events = Event.objects.filter(
        Q(end_date__gte=now) | Q(end_date__isnull=True, date__gte=now)
    ).order_by('date')
    context = {
        'events': events
    }
    return render(request, "upcoming_events.html", context)

def past_events(request):
    now = timezone.localdate()
    events = Event.objects.filter(
        Q(end_date__lt=now) | Q(end_date__isnull=True, date__lt=now)
    ).order_by('-date')
    context = {
        'events': events
    }
    return render(request, "past_events.html", context)


def event_gallery(request, event_id):
    # Get specific event and its gallery images
    event = get_object_or_404(Event, id=event_id)
    gallery_images = event.gallery_images.all()
    context = {
        'event': event,
        'gallery_images': gallery_images
    }
    return render(request, "event_gallery.html", context)

GALLERY_CATEGORY_INFO = {
    GalleryImage.Category.ADVENTURES: {
        'description': 'Outdoor adventures, hikes and time spent exploring together.',
        'icon': 'fas fa-mountain',
    },
    GalleryImage.Category.SERVICE: {
        'description': 'Community projects and service activities carried out by the crew.',
        'icon': 'fas fa-hands-helping',
    },
    GalleryImage.Category.TRAINING: {
        'description': 'Skills, learning and leadership experiences from crew training.',
        'icon': 'fas fa-compass',
    },
    GalleryImage.Category.CAMPS: {
        'description': 'Camps and outdoor experiences shared by Villakazi Rover Crew.',
        'icon': 'fas fa-campground',
    },
    GalleryImage.Category.EVENTS: {
        'description': 'Events and shared experiences from Villakazi Rover Crew.',
        'icon': 'fas fa-calendar-alt',
    },
    GalleryImage.Category.CAMPS_EVENTS: {
        'description': 'Earlier photographs filed under camps and events together.',
        'icon': 'fas fa-images',
    },
    GalleryImage.Category.OTHER: {
        'description': 'More moments from the crew’s activities and fellowship.',
        'icon': 'fas fa-images',
    },
}

GALLERY_CATEGORY_TEMPLATES = {
    GalleryImage.Category.ADVENTURES: 'gallery/Adventures.html',
    GalleryImage.Category.SERVICE: 'gallery/Community_services.html',
    GalleryImage.Category.TRAINING: 'gallery/Trainings.html',
    GalleryImage.Category.CAMPS: 'gallery/Camps.html',
    GalleryImage.Category.EVENTS: 'gallery/Events.html',
}


def _gallery_page(request, category_slug=None):
    category_details = None
    if category_slug is not None:
        category_details = GALLERY_CATEGORY_INFO.get(category_slug)
        if category_details is None:
            raise Http404('Gallery category not found')

    counts = dict(
        GalleryImage.objects.values('category')
        .annotate(total=Count('id'))
        .values_list('category', 'total')
    )
    samples = {
        slug: GalleryImage.objects.filter(category=slug).select_related('event').first()
        for slug, _label in GalleryImage.Category.choices
    }
    categories = [
        {
            'slug': slug,
            'title': label,
            'description': GALLERY_CATEGORY_INFO[slug]['description'],
            'icon': GALLERY_CATEGORY_INFO[slug]['icon'],
            'count': counts.get(slug, 0),
            'image': samples[slug],
        }
        for slug, label in GalleryImage.Category.choices
        if slug != GalleryImage.Category.CAMPS_EVENTS
        or counts.get(slug, 0) > 0
    ]

    gallery_images = GalleryImage.objects.select_related('event').order_by('-uploaded_at')
    category_events = GalleryImage.objects.all()
    if category_slug is not None:
        gallery_images = gallery_images.filter(category=category_slug)
        category_events = category_events.filter(category=category_slug)

    events = Event.objects.filter(gallery_images__in=category_events).distinct().order_by('-date')
    selected_event = None
    event_id = request.GET.get('event', '').strip()

    if event_id.isdecimal():
        selected_event = events.filter(pk=event_id).first()
        if selected_event:
            gallery_images = gallery_images.filter(event=selected_event)

    context = {
        'gallery_images': gallery_images,
        'events': events,
        'categories': categories,
        'category_slug': category_slug,
        'category_title': dict(GalleryImage.Category.choices).get(category_slug),
        'category_description': category_details['description'] if category_details else None,
        'selected_event': selected_event,
        'image_count': gallery_images.count(),
        'is_category_page': category_slug is not None,
    }
    template_name = GALLERY_CATEGORY_TEMPLATES.get(category_slug, 'gallery.html')
    return render(request, template_name, context)


def gallery(request):
    return _gallery_page(request)


def gallery_category(request, category):
    return _gallery_page(request, category)

def patrols(request):
    # DOVE is retired; preserve any historical rows without showing them publicly.
    active_patrol_names = [value for value, _label in Patrol.PATROL_CHOICES]
    patrols_list = Patrol.objects.filter(name__in=active_patrol_names)
    context = {
        'patrols': patrols_list
    }
    return render(request, "patrols.html", context)


def patrol_system(request):
    patrols_list = Patrol.objects.prefetch_related(
        Prefetch('photos', queryset=PatrolPhoto.objects.order_by('uploaded_at', 'id'), to_attr='history_photos')
    )
    patrol_list = list(patrols_list)
    context = {
        'patrols': patrol_list,
        'patrol_count': len(patrol_list),
        'patrol_photo_count': sum(len(patrol.history_photos) for patrol in patrol_list),
    }
    return render(request, 'patrol_system.html', context)

def patrol_detail(request, patrol_name):
    # Get specific patrol and its members, grouped by role
    active_patrol_names = [value for value, _label in Patrol.PATROL_CHOICES]
    patrol = get_object_or_404(Patrol, name=patrol_name.upper(), name__in=active_patrol_names)
    members = patrol.members.filter(is_active=True).order_by('name')

    # Group members by role into an ordered dict for template display
    roles = ['PL', 'APL', 'Secretary', 'Treasurer', 'Member', 'Other']
    role_labels = {
        'PL': 'Patrol Leader',
        'APL': 'Assistant Patrol Leader',
        'Secretary': 'Secretary',
        'Treasurer': 'Treasurer',
        'Member': 'Member',
        'Other': 'Other',
    }
    grouped = OrderedDict()
    for r in roles:
        grouped[role_labels.get(r, r)] = members.filter(role=r)

    context = {
        'patrol': patrol,
        'grouped_members': grouped,
    }
    return render(request, "patrol_detail.html", context)

def crew_leaders(request):
    leaders = CrewLeader.objects.filter(is_active=True).order_by('name')
    context = {
        'crew_leaders': leaders
    }
    return render(request, "crew_leaders.html", context)


def leadership_history(request):
    records = list(LeadershipRecord.objects.all())
    leader_rows = []
    row_sizes = [(3, 'col-xl-4 col-md-6'), (4, 'col-xl-3 col-md-6')]
    offset = 0
    for size, column_class in row_sizes:
        if offset >= len(records):
            break
        row = records[offset:offset + size]
        leader_rows.append({'records': row, 'column_class': column_class})
        offset += len(row)
    while offset < len(records):
        row = records[offset:offset + 2]
        leader_rows.append({'records': row, 'column_class': 'col-xl-6 col-md-6'})
        offset += len(row)
    return render(request, "leadership_history.html", {
        'leader_rows': leader_rows,
        'leadership_record_count': len(records),
    })


def events(request):
    # List all events (upcoming and past) with links to their galleries
    events_qs = Event.objects.order_by('-date')
    context = {
        'events': events_qs
    }
    return render(request, 'events.html', context)

# Placeholder auth views - will be replaced with Supabase integration
from django.contrib.auth.decorators import login_required
from .forms import CrewLeaderForm, PatrolForm, PatrolMemberForm


from django.contrib.auth import authenticate, login, logout


def login_view(request):
    # Supabase-backed login (username or email)
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        # Use the SupabaseAuthBackend via Django authenticate API
        user = authenticate(request, username=username, password=password)
        if user is not None:
            # authenticate() records the backend that succeeded on the user.
            # Keep that backend so local Django accounts work alongside Supabase.
            login(request, user)
            messages.success(request, 'Logged in successfully')
            if user.is_staff:
                return redirect('/admin/')
            return redirect('home')
        else:
            messages.error(request, 'Invalid credentials')
            return redirect('login')
    return render(request, 'login.html')


def logout_view(request):
    """Sign out from Supabase (if possible) then clear Django session.

    Supabase server-side sign_out may be best-effort; we catch and log errors
    without preventing the Django logout to ensure the user is logged out locally.
    """
    try:
        from supabase import create_client
        import logging
        supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
        # Try to sign out; if this fails, log and continue
        try:
            supabase.auth.sign_out()
        except Exception as e:
            logging.exception("Supabase sign_out failed: %s", e)
    except Exception as e:
        # If the Supabase client can't be created, log and continue
        import logging
        logging.exception("Failed to initialize Supabase client for sign_out: %s", e)

    # Clear Django session
    logout(request)
    try:
        messages.info(request, 'Logged out')
    except Exception:
        # Messages framework or middleware may not be present in tests
        pass
    return redirect('home')


# CrewLeader CRUD (admin-only for now via is_staff)
@login_required
def create_crew_leader(request):
    if not request.user.is_staff:
        messages.error(request, 'Please sign in with an authorized account to continue.')
        return redirect('crew_leaders')

    if request.method == 'POST':
        form = CrewLeaderForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Crew leader created')
            return redirect('crew_leaders')
    else:
        form = CrewLeaderForm()
    return render(request, 'forms/crew_leader_form.html', {'form': form})

# Event CRUD (admin-only)
from .forms import EventForm

@login_required
def create_event(request):
    if not request.user.is_staff:
        messages.error(request, 'Please sign in with an authorized account to continue.')
        return redirect('gallery')

    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Event created')
            return redirect('gallery')
    else:
        form = EventForm()
    return render(request, 'forms/event_form.html', {'form': form})

@login_required
def edit_event(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Please sign in with an authorized account to continue.')
        return redirect('gallery')
    event = get_object_or_404(Event, id=pk)
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, 'Event updated')
            return redirect('gallery')
    else:
        form = EventForm(instance=event)
    return render(request, 'forms/event_form.html', {'form': form, 'event': event})

@login_required
def delete_event(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Please sign in with an authorized account to continue.')
        return redirect('gallery')
    event = get_object_or_404(Event, id=pk)
    if request.method == 'POST':
        event.delete()
        messages.success(request, 'Event deleted')
        return redirect('gallery')
    return render(request, 'forms/confirm_delete.html', {'object': event})

# Patrol CRUD (admin-only)
@login_required
def create_patrol(request):
    if not request.user.is_staff:
        messages.error(request, 'Please sign in with an authorized account to continue.')
        return redirect('patrols')
    if request.method == 'POST':
        form = PatrolForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patrol created')
            return redirect('patrols')
    else:
        form = PatrolForm()
    return render(request, 'forms/patrol_form.html', {'form': form})

@login_required
def edit_patrol(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Please sign in with an authorized account to continue.')
        return redirect('patrols')
    patrol = get_object_or_404(Patrol, id=pk)
    if request.method == 'POST':
        form = PatrolForm(request.POST, instance=patrol)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patrol updated')
            return redirect('patrols')
    else:
        form = PatrolForm(instance=patrol)
    return render(request, 'forms/patrol_form.html', {'form': form, 'patrol': patrol})

@login_required
def delete_patrol(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Please sign in with an authorized account to continue.')
        return redirect('patrols')
    patrol = get_object_or_404(Patrol, id=pk)
    if request.method == 'POST':
        patrol.delete()
        messages.success(request, 'Patrol deleted')
        return redirect('patrols')
    return render(request, 'forms/confirm_delete.html', {'object': patrol})

# PatrolMember CRUD (admin-only)
@login_required
def create_patrol_member(request):
    if not request.user.is_staff:
        messages.error(request, 'Please sign in with an authorized account to continue.')
        return redirect('patrols')
    if request.method == 'POST':
        form = PatrolMemberForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patrol member created')
            return redirect('patrols')
    else:
        form = PatrolMemberForm()
    return render(request, 'forms/patrol_member_form.html', {'form': form})

@login_required
def edit_patrol_member(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Please sign in with an authorized account to continue.')
        return redirect('patrols')
    member = get_object_or_404(PatrolMember, id=pk)
    if request.method == 'POST':
        form = PatrolMemberForm(request.POST, request.FILES, instance=member)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patrol member updated')
            return redirect('patrols')
    else:
        form = PatrolMemberForm(instance=member)
    return render(request, 'forms/patrol_member_form.html', {'form': form, 'member': member})

@login_required
def delete_patrol_member(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Please sign in with an authorized account to continue.')
        return redirect('patrols')
    member = get_object_or_404(PatrolMember, id=pk)
    if request.method == 'POST':
        member.delete()
        messages.success(request, 'Patrol member deleted')
        return redirect('patrols')
    return render(request, 'forms/confirm_delete.html', {'object': member})

@login_required
def edit_crew_leader(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Please sign in with an authorized account to continue.')
        return redirect('crew_leaders')
    leader = get_object_or_404(CrewLeader, id=pk)
    if request.method == 'POST':
        form = CrewLeaderForm(request.POST, request.FILES, instance=leader)
        if form.is_valid():
            form.save()
            messages.success(request, 'Crew leader updated')
            return redirect('crew_leaders')
    else:
        form = CrewLeaderForm(instance=leader)
    return render(request, 'forms/crew_leader_form.html', {'form': form, 'leader': leader})

@login_required
def delete_crew_leader(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Please sign in with an authorized account to continue.')
        return redirect('crew_leaders')
    leader = get_object_or_404(CrewLeader, id=pk)
    if request.method == 'POST':
        leader.delete()
        messages.success(request, 'Crew leader deleted')
        return redirect('crew_leaders')
    return render(request, 'forms/confirm_delete.html', {'object': leader})
