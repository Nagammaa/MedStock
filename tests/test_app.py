
import pytest
from datetime import date, timedelta

from app import app, db
from models import User, Medicine, StockTransaction


@pytest.fixture
def client():
    app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key",
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
        WTF_CSRF_ENABLED=False
    )

    with app.app_context():
        db.create_all()

        # Create a test admin account
        admin = User(username="testadmin")
        admin.set_password("Test@123")

        db.session.add(admin)
        db.session.commit()

        yield app.test_client()

        db.session.remove()
        db.drop_all()


def login(client):
    return client.post(
        "/login",
        data={
            "username": "testadmin",
            "password": "Test@123"
        },
        follow_redirects=True
    )


def test_home_redirects_to_login(client):
    response = client.get("/")
    assert response.status_code == 302


def test_login_page_loads(client):
    response = client.get("/login")
    assert response.status_code == 200


def test_successful_login(client):
    response = login(client)
    assert response.status_code == 200
    assert b"Welcome to MedStock!" in response.data


def test_invalid_login(client):
    response = client.post(
        "/login",
        data={
            "username": "wronguser",
            "password": "wrongpassword"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Invalid username or password." in response.data


def test_dashboard_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302


def test_dashboard_loads_after_login(client):
    login(client)

    response = client.get("/dashboard")

    assert response.status_code == 200
    assert b"MedStock" in response.data


def test_dashboard_shows_medicines_expiring_within_30_days(client):
    login(client)
    today = date.today()

    with app.app_context():
        db.session.add_all([
            Medicine(
                name="Soon Medicine", category="Tablet",
                batch_number="SOON001", quantity=5,
                minimum_stock=1, price=1.0,
                expiry_date=today + timedelta(days=30)
            ),
            Medicine(
                name="Later Medicine", category="Tablet",
                batch_number="LATER001", quantity=5,
                minimum_stock=1, price=1.0,
                expiry_date=today + timedelta(days=31)
            )
        ])
        db.session.commit()

    response = client.get("/dashboard")

    assert response.status_code == 200
    assert b"Expiring Soon" in response.data
    assert b'<h2 class="text-warning">1</h2>' in response.data


def test_add_medicine(client):
    login(client)

    response = client.post(
        "/medicines/add",
        data={
            "name": "Test Paracetamol",
            "category": "Tablet",
            "batch_number": "TEST001",
            "quantity": "100",
            "minimum_stock": "10",
            "price": "5.50",
            "expiry_date": (
                date.today() + timedelta(days=365)
            ).strftime("%Y-%m-%d")
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Medicine added successfully." in response.data

    with app.app_context():
        medicine = Medicine.query.filter_by(
            batch_number="TEST001"
        ).first()

        assert medicine is not None
        assert medicine.quantity == 100


def test_medicine_category_filter(client):
    login(client)
    expiry_date = date.today() + timedelta(days=365)

    with app.app_context():
        db.session.add_all([
            Medicine(
                name="Paracetamol", category="Tablet",
                batch_number="TABLET001", quantity=10,
                minimum_stock=2, price=1.5, expiry_date=expiry_date
            ),
            Medicine(
                name="Cough Syrup", category="Liquid",
                batch_number="LIQUID001", quantity=5,
                minimum_stock=1, price=3.0, expiry_date=expiry_date
            )
        ])
        db.session.commit()

    response = client.get("/medicines?category=Tablet")

    assert response.status_code == 200
    assert b"Paracetamol" in response.data
    assert b"Cough Syrup" not in response.data
    assert b'value="Tablet"' in response.data


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"
    assert response.json["database"] == "connected"


def test_transaction_type_filter(client):
    login(client)
    expiry_date = date.today() + timedelta(days=365)

    with app.app_context():
        medicine = Medicine(
            name="Transaction Medicine", category="Tablet",
            batch_number="TRANSACTION001", quantity=5,
            minimum_stock=1, price=1.0, expiry_date=expiry_date
        )
        db.session.add(medicine)
        db.session.flush()
        db.session.add_all([
            StockTransaction(
                medicine_id=medicine.id,
                transaction_type="IN",
                quantity=10
            ),
            StockTransaction(
                medicine_id=medicine.id,
                transaction_type="OUT",
                quantity=5
            )
        ])
        db.session.commit()

    response = client.get("/transactions?type=OUT")

    assert response.status_code == 200
    assert b"Stock Out" in response.data
    assert b'class="badge bg-success">Stock In' not in response.data
    assert b'value="OUT"' in response.data
