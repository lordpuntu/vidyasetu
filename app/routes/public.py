"""
VidyaSetu – Public routes.
Landing page, About, Features, Contact.
No login required.
"""
from flask import Blueprint, render_template

public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def index():
    return render_template("public/index.html", page="home")


@public_bp.route("/about")
def about():
    return render_template("public/about.html", page="about")


@public_bp.route("/features")
def features():
    return render_template("public/features.html", page="features")


@public_bp.route("/contact")
def contact():
    return render_template("public/contact.html", page="contact")


@public_bp.route("/privacy")
def privacy():
    return render_template("public/privacy.html", page="privacy")


@public_bp.route("/terms")
def terms():
    return render_template("public/terms.html", page="terms")
