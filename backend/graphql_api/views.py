from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.http import JsonResponse
from graphene.validation import depth_limit_validator
from graphene_django.views import GraphQLView
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication


class JWTGraphQLView(GraphQLView):
    validation_rules = (depth_limit_validator(max_depth=settings.GRAPHQL_MAX_DEPTH),)

    def dispatch(self, request, *args, **kwargs):
        request.user = AnonymousUser()
        try:
            result = JWTAuthentication().authenticate(request)
        except AuthenticationFailed:
            return JsonResponse(
                {"errors": [{"message": "Jeton invalide ou expiré."}]},
                status=401,
            )
        if result is not None:
            request.user = result[0]
        return super().dispatch(request, *args, **kwargs)
