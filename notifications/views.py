from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.forms import AuthenticationForm
from .forms import NotificationForm,RegisterForm
from .models import Notification
from django.contrib.auth import login
from django.contrib.auth.models import Group
from django.contrib.auth.models import User



def is_admin_user(user):
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name='Admins').exists()
    )


def is_teacher_user(user):
    return user.is_authenticated and user.groups.filter(name='Teachers').exists()


def can_publish(user):
    return is_admin_user(user) or is_teacher_user(user)


def can_edit_notice(user, notice):
    if is_admin_user(user):
        return True
    if is_teacher_user(user) and notice.created_by == user:
        return True
    return False


def show_all_notifications(request):
    if not request.user.is_authenticated:
        login_form = AuthenticationForm()
        return render(request, 'notifications/welcome.html', {
            'form': login_form,
        })
    status = request.GET.get('status', 'all')
    search = request.GET.get('search', '').strip()

    notices = Notification.objects.all()
    total_count = notices.count()
    valid_count = notices.filter(valid=True).count()
    expired_count = notices.filter(valid=False).count()

    if status == 'valid':
        notices = notices.filter(valid=True)
    elif status == 'expired':
        notices = notices.filter(valid=False)

    if search:
        notices = notices.filter(
            Q(notification_info__icontains=search)
            | Q(contact_person_name__icontains=search)
            | Q(email__icontains=search)
        )

    cards = [
        {'obj': n, 'can_edit': can_edit_notice(request.user, n)}
        for n in notices
    ]

    return render(request, 'notifications/show_all.html', {
        'cards': cards,
        'status_filter': status,
        'search_text': search,
        'total_count': total_count,
        'valid_count': valid_count,
        'expired_count': expired_count,
        'can_publish': can_publish(request.user),
        'is_admin': is_admin_user(request.user),
        'is_teacher': is_teacher_user(request.user),
    })


@login_required
def add_notification(request):
    if not can_publish(request.user):
        raise PermissionDenied("Only Teachers and Admins can add notifications.")

    if request.method == 'POST':
        form = NotificationForm(request.POST, request.FILES)
        if form.is_valid():
            notice = form.save(commit=False)
            notice.created_by = request.user
            notice.save()
            return redirect('show_all_notifications')
    else:
        form = NotificationForm()

    return render(request, 'notifications/notification_form.html', {
        'form': form,
        'title': 'Add Notification',
        'can_publish': True,
        'is_admin': is_admin_user(request.user),
        'is_teacher': is_teacher_user(request.user),
    })


@login_required
def update_notification(request, pk):
    notice = get_object_or_404(Notification, pk=pk)
    if not can_edit_notice(request.user, notice):
        raise PermissionDenied("You can only edit your own notifications.")

    if request.method == 'POST':
        form = NotificationForm(request.POST, request.FILES, instance=notice)
        if form.is_valid():
            form.save()
            return redirect('show_all_notifications')
    else:
        form = NotificationForm(instance=notice)

    return render(request, 'notifications/notification_form.html', {
        'form': form,
        'title': 'Update Notification',
        'can_publish': True,
        'is_admin': is_admin_user(request.user),
        'is_teacher': is_teacher_user(request.user),
    })


@login_required
def delete_notification(request, pk):
    notice = get_object_or_404(Notification, pk=pk)
    if not can_edit_notice(request.user, notice):
        raise PermissionDenied("You can only delete your own notifications.")

    if request.method == 'POST':
        notice.delete()
        return redirect('show_all_notifications')

    return render(request, 'notifications/delete_confirm.html', {
        'notification': notice,
        'can_publish': True,
        'is_admin': is_admin_user(request.user),
        'is_teacher': is_teacher_user(request.user),
    })
def register_user(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            role_name = form.cleaned_data['role']
            group, _ = Group.objects.get_or_create(name=role_name)
            user.groups.add(group)
            login(request, user)
            return redirect('show_all_notifications')
    else:
        form = RegisterForm()

    return render(request, 'registration/register.html', {'form': form})
def direct_password_reset(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        new_password = request.POST.get('new_password', '').strip()

        user = User.objects.filter(username=username, email=email).first()
        if user and len(new_password) >= 6:
            user.set_password(new_password)
            user.save()
            return redirect('login')
        elif not user:
            error = "Username and Email do not match any account."
        else:
            error = "Password must be at least 6 characters long."

    return render(request, 'registration/direct_reset.html', {'error': error})
