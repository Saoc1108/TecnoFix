#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys # <-- AÑADIR ESTA LÍNEA

def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tecnofix.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    # VAMOS A AÑADIR ESTAS LÍNEAS DE DIAGNÓSTICO AQUÍ
    print("--- RUTAS DE BÚSQUEDA DE PYTHON (sys.path) ---")
    for path in sys.path:
        print(path)
    print("------------------------------------------")

    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
