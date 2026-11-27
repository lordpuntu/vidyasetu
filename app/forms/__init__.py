"""
VidyaSetu – Forms package.
"""
from .auth_forms import LoginForm, StudentRegistrationForm, PasswordResetRequestForm, PasswordResetForm
from .profile_forms import ProfileForm, ChangePasswordForm

__all__ = [
    "LoginForm",
    "StudentRegistrationForm",
    "PasswordResetRequestForm",
    "PasswordResetForm",
    "ProfileForm",
    "ChangePasswordForm",
]
