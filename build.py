import os

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'result_system.settings')
django.setup()

from django.core.management import call_command

call_command('migrate', '--noinput')
