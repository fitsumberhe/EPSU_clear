#!/usr/bin/env bash
set -euo pipefail

python - << 'PY'
from pathlib import Path

urls_path = Path("config/urls.py")
content = urls_path.read_text(encoding="utf-8")

if "RedirectView" not in content:
    content = content.replace(
        "from django.urls import include, path",
        "from django.urls import include, path\nfrom django.views.generic import RedirectView",
        1,
    )

if 'path("", RedirectView.as_view' not in content:
    content = content.replace(
        "urlpatterns = [\n",
        'urlpatterns = [\n    path("", RedirectView.as_view(url="/accounts/login/", permanent=False)),\n',
        1,
    )

urls_path.write_text(content, encoding="utf-8")
print("Updated config/urls.py")
PY

python manage.py check
exec python manage.py runserver 0.0.0.0:8000
