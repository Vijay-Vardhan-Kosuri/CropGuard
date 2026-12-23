from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


class AuthRateThrottle(AnonRateThrottle):
    scope = "auth"


class MLInferenceRateThrottle(UserRateThrottle):
    scope = "ml_inference"
