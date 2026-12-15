"""Demo mode tests (REQ-18 role switcher, REQ-19 demo data reset)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import DEMO_ACCOUNTS, create_app  # noqa: E402
from models import Course, Offering, Student, User, db  # noqa: E402
from seed import load_demo_data  # noqa: E402


def make_app(tmp_path, demo):
    app = create_app({"TESTING": True, "DEMO_MODE": demo,
                      "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'demo.db'}"})
    with app.app_context():
        load_demo_data()
    return app


@pytest.fixture()
def demo_app(tmp_path):
    return make_app(tmp_path, demo=True)


@pytest.fixture()
def client(demo_app):
    return demo_app.test_client()


def switch(client, key):
    return client.post(f"/demo/switch/{key}", follow_redirects=True)


# ---- demo mode is off by default ---------------------------------------------
def test_demo_mode_is_off_by_default(tmp_path):
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'x.db'}"})
    assert app.config["DEMO_MODE"] is False


def test_demo_routes_return_404_when_demo_mode_off(tmp_path):
    client = make_app(tmp_path, demo=False).test_client()
    assert client.post("/demo/switch/admin").status_code == 404
    assert client.post("/demo/reset").status_code == 404
    page = client.get("/login").data
    assert b"Quick demo access" not in page and b"/demo/switch/" not in page


def test_demo_switch_cannot_bypass_login_when_off(tmp_path):
    client = make_app(tmp_path, demo=False).test_client()
    client.post("/demo/switch/admin")
    r = client.get("/admin")
    assert r.status_code == 302 and "/login" in r.location


# ---- REQ-18 role switcher -----------------------------------------------------
def test_login_page_lists_demo_accounts(client):
    page = client.get("/login").data
    assert b"Quick demo access" in page
    for account in DEMO_ACCOUNTS:
        assert f"/demo/switch/{account['key']}".encode() in page


def test_switch_logs_in_without_password(client):
    r = switch(client, "bilal")
    assert b"Now viewing as Mr. Bilal Ahmed" in r.data
    assert b"My courses" in r.data and b"CS302L" in r.data


def test_switch_between_roles_in_one_session(client):
    assert b"Admin dashboard" in switch(client, "admin").data
    r = switch(client, "hamza")
    assert b"Welcome, Hamza Sheikh" in r.data
    assert client.get("/admin").status_code == 403      # really logged in as the student now


def test_switch_unknown_account_is_404(client):
    assert client.post("/demo/switch/nobody").status_code == 404


def test_switch_requires_post(client):
    assert client.get("/demo/switch/admin").status_code == 405


def test_switch_to_deleted_account_warns(client, demo_app):
    with demo_app.app_context():   # e.g. the admin changed this account's email
        User.query.filter_by(email="ayesha@test.com").first().email = "changed@test.com"
        db.session.commit()
    r = switch(client, "ayesha")
    assert b"That demo account no longer exists. Reset the demo data." in r.data


def test_sidebar_shows_demo_panel(client):
    page = switch(client, "admin").data
    assert b"Demo mode" in page and b"Reset demo data" in page


@pytest.mark.parametrize("key, status", [("ali", b"Good Standing"), ("areeba", b"Probation")])
def test_demo_students_show_documented_status(client, key, status):
    assert status in switch(client, key).data


# ---- REQ-19 reset demo data ---------------------------------------------------
def test_reset_restores_demo_data(client, demo_app):
    switch(client, "admin")
    with demo_app.app_context():
        se301 = Offering.query.join(Course).filter(Course.code == "SE301").first().id
    client.post(f"/admin/offerings/{se301}/publish")
    client.post("/admin/courses/new", data={"code": "NEW1", "title": "Temp", "credit_hours": "3"})
    with demo_app.app_context():
        assert db.session.get(Offering, se301).result_status == "published"
        assert Course.query.filter_by(code="NEW1").first() is not None

    r = client.post("/demo/reset", follow_redirects=True)
    assert b"Demo data has been reset" in r.data
    with demo_app.app_context():
        assert Course.query.filter_by(code="NEW1").first() is None
        assert Course.query.count() == 5 and Student.query.count() == 10
        statuses = {o.course.code: o.result_status for o in Offering.query.all()}
        assert statuses == {"CS101": "published", "CS201": "published", "CS301": "published",
                            "SE301": "submitted", "CS302L": "draft"}


def test_reset_keeps_you_logged_in_as_the_same_user(client):
    switch(client, "hamza")
    r = client.post("/demo/reset", follow_redirects=True)
    assert b"Welcome, Hamza Sheikh" in r.data


def test_reset_from_login_page_works_when_logged_out(client, demo_app):
    r = client.post("/demo/reset", follow_redirects=True)
    assert b"Demo data has been reset" in r.data and b"Welcome back" in r.data
    with demo_app.app_context():
        assert User.query.filter_by(email="admin@test.com").first() is not None
