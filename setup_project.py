"""
One-time project setup: migrate, admin superuser, Teacher group + teacher user.

Fill .env values first, then run:
    python setup_project.py
"""
import os
import sys

from load_env import load_local_env

load_local_env()

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'result_system.settings')

import django

django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
User = get_user_model()


def require_env(name):
    value = os.environ.get(name, '').strip()
    if not value:
        print(f'ERROR: {name} is missing in .env')
        sys.exit(1)
    return value


def get_or_create_user(username, email, password, is_staff=False, is_superuser=False):
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            'email': email,
            'is_staff': is_staff,
            'is_superuser': is_superuser,
            'is_active': True,
        },
    )
    if created or not user.check_password(password):
        user.set_password(password)
        user.email = email
        user.is_staff = is_staff
        user.is_superuser = is_superuser
        user.is_active = True
        user.save()
        action = 'Created' if created else 'Updated'
    else:
        action = 'Already exists'
    print(f'  {action}: {username}')
    return user


def main():
    print('Checking .env...')
    require_env('DATABASE_URL')
    require_env('SECRET_KEY')
    admin_username = require_env('ADMIN_USERNAME')
    admin_email = require_env('ADMIN_EMAIL')
    admin_password = require_env('ADMIN_PASSWORD')

    teacher_username = os.environ.get('TEACHER_USERNAME', '').strip()
    teacher_email = os.environ.get('TEACHER_EMAIL', '').strip()
    teacher_password = os.environ.get('TEACHER_PASSWORD', '').strip()

    print('\nRunning migrations...')
    call_command('migrate', '--noinput')

    print('\nCreating Teacher group...')
    teacher_group, created = Group.objects.get_or_create(name='Teacher')
    print(f'  {"Created" if created else "Already exists"}: Teacher group')

    print('\nCreating admin superuser...')
    get_or_create_user(
        admin_username,
        admin_email,
        admin_password,
        is_staff=True,
        is_superuser=True,
    )

    if teacher_username and teacher_email and teacher_password:
        print('\nCreating teacher user...')
        teacher_user = get_or_create_user(
            teacher_username,
            teacher_email,
            teacher_password,
            is_staff=True,
            is_superuser=False,
        )
        teacher_user.groups.add(teacher_group)
        print(f'  Added {teacher_username} to Teacher group')
    else:
        print('\nSkipping teacher user (TEACHER_* not set in .env)')

    print('\nSetup complete!')
    print(f'  Admin login:  https://myresult-two.vercel.app/admin/')
    print(f'  Admin user:   {admin_username}')
    if teacher_username:
        print(f'  Teacher user: {teacher_username}')
        print(f'  Teacher URL:  https://myresult-two.vercel.app/teacher/')


if __name__ == '__main__':
    main()
