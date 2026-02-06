from functools import wraps
from django.http import JsonResponse, HttpResponseForbidden
from django.core.exceptions import ObjectDoesNotExist

def role_required(*roles):
    def deco(view):
        @wraps(view)
        def wrapper(request, *a, **kw):
            if not request.user.is_authenticated:
                return JsonResponse({"ok": False, "error": "auth_required"}, status=401)
            # Perfil robusto: atrapa RelatedObjectDoesNotExist
            try:
                prof = request.user.profile
            except ObjectDoesNotExist:
                prof = None
            if not prof or (roles and prof.role not in roles):
                return HttpResponseForbidden("forbidden")
            return view(request, *a, **kw)
        return wrapper
    return deco

