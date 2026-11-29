# SPDX-License-Identifier: MIT

import mimetypes
from pathlib import Path

from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.urls import path, re_path
from django.views.decorators.http import require_safe
from django.views.static import serve

from cvat.urls import urlpatterns as cvat_urls


WEB_ROOT = settings.BASE_DIR.parent / "web"
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/javascript", ".mjs")
mimetypes.add_type("application/wasm", ".wasm")


@require_safe
def frontend(request: HttpRequest, resource: str = "") -> HttpResponse:
    is_asset = resource.startswith("assets/") or bool(Path(resource).suffix)
    response = serve(request, resource if is_asset else "index.html", document_root=WEB_ROOT)
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Embedder-Policy"] = "credentialless"
    response.headers["Service-Worker-Allowed"] = "/"
    if not is_asset:
        response.headers["Cache-Control"] = "no-store"
    return response


urlpatterns = [
    path("", frontend),
    *cvat_urls,
    re_path(r"^(?P<resource>(?!(?:api|static|admin|django-rq|profiler)(?:/|$)).+)$", frontend),
]

