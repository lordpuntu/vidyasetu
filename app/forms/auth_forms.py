"""
VidyaSetu – Authentication forms with CSRF protection and validation.
"""
import re

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    EmailField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    Optional,
    Regexp,
    ValidationError,
)


SUPPORTED_LANGUAGES = [
    ("en", "English"),
    ("kn", "ಕನ್ನಡ (Kannada)"),
    ("hi", "हिन्दी (Hindi)"),
    ("te", "తెలుగు (Telugu)"),
    ("ta", "தமிழ் (Tamil)"),
]

CLASS_CHOICES = [("", "Select your class")] + [
    (str(i), f"Class {i}") for i in range(1, 11)
] + [
    ("11", "Class 11 / I PUC"),
    ("12", "Class 12 / II PUC"),
]

STREAM_CHOICES = [
    ("", "Select stream (Class 11–12 only)"),
    ("science", "Science"),
    ("commerce", "Commerce"),
    ("arts", "Arts / Humanities"),
    ("na", "Not Applicable"),
]


def _password_strength(form, field):
    """Password must be at least 8 chars with one letter and one number."""
    pw = field.data
    if len(pw) < 8:
        raise ValidationError("Password must be at least 8 characters long.")
    if not re.search(r"[A-Za-z]", pw):
        raise ValidationError("Password must contain at least one letter.")
    if not re.search(r"\d", pw):
        raise ValidationError("Password must contain at least one number.")


class LoginForm(FlaskForm):
    """Login form – accepts username or email."""
    login = StringField(
        "Username or Email",
        validators=[DataRequired(message="Please enter your username or email.")],
        render_kw={"placeholder": "Username or Email", "autofocus": True},
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Please enter your password.")],
        render_kw={"placeholder": "Password"},
    )
    remember_me = BooleanField("Keep me signed in")
    submit = SubmitField("Sign In")


class StudentRegistrationForm(FlaskForm):
    """Student self-registration form."""

    first_name = StringField(
        "First Name",
        validators=[
            DataRequired(),
            Length(min=2, max=100, message="First name must be 2–100 characters."),
            Regexp(r"^[A-Za-z\u0900-\u097F\u0C00-\u0C7F\u0C80-\u0CFF\u0B80-\u0BFF\s\'-]+$",
                   message="First name contains invalid characters."),
        ],
        render_kw={"placeholder": "First Name"},
    )
    last_name = StringField(
        "Last Name",
        validators=[
            DataRequired(),
            Length(min=1, max=100, message="Last name must be 1–100 characters."),
            Regexp(r"^[A-Za-z\u0900-\u097F\u0C00-\u0C7F\u0C80-\u0CFF\u0B80-\u0BFF\s\'-]+$",
                   message="Last name contains invalid characters."),
        ],
        render_kw={"placeholder": "Last Name"},
    )
    username = StringField(
        "Username",
        validators=[
            DataRequired(),
            Length(min=3, max=80, message="Username must be 3–80 characters."),
            Regexp(r"^[A-Za-z0-9_.-]+$",
                   message="Username may only contain letters, numbers, dots, dashes and underscores."),
        ],
        render_kw={"placeholder": "Choose a username"},
    )
    email = EmailField(
        "Email Address",
        validators=[
            DataRequired(),
            Email(message="Please enter a valid email address."),
            Length(max=255),
        ],
        render_kw={"placeholder": "your@email.com"},
    )
    mobile = StringField(
        "Mobile Number (optional)",
        validators=[
            Optional(),
            Regexp(r"^[6-9]\d{9}$", message="Enter a valid 10-digit Indian mobile number."),
        ],
        render_kw={"placeholder": "10-digit mobile number"},
    )
    class_id = SelectField(
        "Your Class",
        choices=CLASS_CHOICES,
        validators=[DataRequired(message="Please select your class.")],
    )
    stream = SelectField(
        "Stream (for Class 11 & 12)",
        choices=STREAM_CHOICES,
        validators=[Optional()],
    )
    preferred_language = SelectField(
        "Preferred Language",
        choices=SUPPORTED_LANGUAGES,
        default="en",
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            _password_strength,
        ],
        render_kw={"placeholder": "Create a strong password"},
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords do not match."),
        ],
        render_kw={"placeholder": "Re-enter your password"},
    )
    agree_terms = BooleanField(
        "I agree to the Terms of Service and Privacy Policy",
        validators=[DataRequired(message="You must agree to the terms to register.")],
    )
    submit = SubmitField("Create Account")

    def validate_username(self, field):
        from app.models.user import User
        if User.query.filter_by(username=field.data.strip()).first():
            raise ValidationError("This username is already taken. Please choose another.")

    def validate_email(self, field):
        from app.models.user import User
        if User.query.filter_by(email=field.data.strip().lower()).first():
            raise ValidationError("An account with this email already exists.")

    def validate_class_id(self, field):
        if field.data not in [str(i) for i in range(1, 13)]:
            raise ValidationError("Please select a valid class.")


class PasswordResetRequestForm(FlaskForm):
    """Request a password reset link by email."""
    email = EmailField(
        "Registered Email Address",
        validators=[
            DataRequired(),
            Email(message="Please enter a valid email address."),
        ],
        render_kw={"placeholder": "your@email.com"},
    )
    submit = SubmitField("Send Reset Link")


class PasswordResetForm(FlaskForm):
    """Set a new password using a reset token."""
    password = PasswordField(
        "New Password",
        validators=[
            DataRequired(),
            _password_strength,
        ],
        render_kw={"placeholder": "New password"},
    )
    confirm_password = PasswordField(
        "Confirm New Password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords do not match."),
        ],
        render_kw={"placeholder": "Re-enter new password"},
    )
    submit = SubmitField("Reset Password")
