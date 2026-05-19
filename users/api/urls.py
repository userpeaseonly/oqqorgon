from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    LoginView,
    LogoutView,
    MeView,
    MyCourseProgressView,
    MyReferralsView,
    MyReferralUrlView,
    MySocialView,
    MyTeachersView,
    PublicReferralSubmitView,
    SetFaceImageView,
    SetLocationView,
    SetProfilePictureView,
    PasswordResetRequestView,
    PasswordResetVerifyView,
    PasswordResetConfirmView,
)

urlpatterns = [
    path('login/', LoginView.as_view(), name='auth-login'),
    path('logout/', LogoutView.as_view(), name='auth-logout'),
    path('refresh/', TokenRefreshView.as_view(), name='auth-refresh'),
    path('me/', MeView.as_view(), name='auth-me'),
    path('me/location/', SetLocationView.as_view(), name='auth-me-set-location'),
    path('me/profile-picture/', SetProfilePictureView.as_view(), name='auth-me-set-profile-picture'),
    path('me/face-image/', SetFaceImageView.as_view(), name='auth-me-set-face-image'),
    path('me/referrals/', MyReferralsView.as_view(), name='auth-me-referrals'),
    path('me/referral-url/', MyReferralUrlView.as_view(), name='auth-me-referral-url'),
    path('me/teachers/', MyTeachersView.as_view(), name='auth-me-teachers'),
    path('me/course-progress/', MyCourseProgressView.as_view(), name='auth-me-course-progress'),
    path('me/social/', MySocialView.as_view(), name='auth-me-social'),

    # Public referral submission (Method 2 — no auth required)
    path('referrals/submit/', PublicReferralSubmitView.as_view(), name='referral-public-submit'),

    # Password reset — 3-step OTP flow
    path('password-reset/', PasswordResetRequestView.as_view(), name='auth-password-reset-request'),
    path('password-reset/verify/', PasswordResetVerifyView.as_view(), name='auth-password-reset-verify'),
    path('password-reset/confirm/', PasswordResetConfirmView.as_view(), name='auth-password-reset-confirm'),
]
