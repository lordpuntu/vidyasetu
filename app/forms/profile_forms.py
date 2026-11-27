"""
VidyaSetu – Profile forms.
"""
from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import EmailField, PasswordField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, Regexp

from app.forms.auth_forms import SUPPORTED_LANGUAGES, CLASS_CHOICES, STREAM_CHOICES, _password_strength


class ProfileForm(FlaskForm):
    """Edit personal profile information."""

    first_name = StringField(
        "First Name",
        validators=[DataRequired(), Length(min=2, max=100)],
    )
    last_name = StringField(
        "Last Name",
        validators=[DataRequired(), Length(min=1, max=100)],
    )
    mobile = StringField(
        "Mobile Number",
        validators=[
            Optional(),
            Regexp(r"^[6-9]\d{9}$", message="Enter a valid 10-digit Indian mobile number."),
        ],
    )
    preferred_language = SelectField(
        "Preferred Language",
        choices=SUPPORTED_LANGUAGES,
    )
    class_id = SelectField(
        "Your Class",
        choices=CLASS_CHOICES,
        validators=[Optional()],
    )
    stream = SelectField(
        "Stream",
        choices=STREAM_CHOICES,
        validators=[Optional()],
    )
    profile_picture = FileField(
        "Profile Picture",
        validators=[
            Optional(),
            FileAllowed(["jpg", "jpeg", "png", "webp"], "Only image files are allowed."),
        ],
    )
    submit = SubmitField("Save Changes")


class ChangePasswordForm(FlaskForm):
    """Change password from profile settings."""

    current_password = PasswordField(
        "Current Password",
        validators=[DataRequired()],
        render_kw={"placeholder": "Current password"},
    )
    new_password = PasswordField(
        "New Password",
        validators=[DataRequired(), _password_strength],
        render_kw={"placeholder": "New password"},
    )
    confirm_password = PasswordField(
        "Confirm New Password",
        validators=[
            DataRequired(),
            EqualTo("new_password", message="Passwords do not match."),
        ],
        render_kw={"placeholder": "Re-enter new password"},
    )
    submit = SubmitField("Change Password")
