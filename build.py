import os

from load_env import load_local_env

load_local_env()

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'result_system.settings')
django.setup()

from django.core.management import call_command

call_command('collectstatic', '--noinput')
call_command('migrate', '--noinput')
