
import os
from datetime import date, datetime, timedelta

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, jsonify
)

from flask_login import (
    LoginManager, login_user, login_required,
    logout_user, current_user
)

from sqlalchemy import func, text
from sqlalchemy.exc import IntegrityError

from config import Config
from models import db, User, Medicine, StockTransaction


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.login_message = "Please log in to access MedStock."
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

@app.cli.command("init-db")
def init_db():
    db.create_all()

    if not User.query.filter_by(username="admin").first():
        admin = User(username="admin")
        admin.set_password(
            os.getenv("ADMIN_PASSWORD", "Admin@123")
        )

        db.session.add(admin)
        db.session.commit()

        print("Demo admin created successfully.")
    else:
        print("Database already initialized.")


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


# --------------------------------------------------
# LOGIN
# --------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)

            flash("Welcome to MedStock!", "success")

            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------

@app.route("/logout")
@login_required
def logout():

    logout_user()

    flash("You have been logged out.", "success")

    return redirect(url_for("login"))


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

@app.route("/dashboard")
@login_required
def dashboard():

    today = date.today()

    total_medicines = Medicine.query.count()

    total_units = db.session.query(
        func.coalesce(func.sum(Medicine.quantity), 0)
    ).scalar()

    # Calculate the total value of available medicine stock
    total_inventory_value = db.session.query(
        func.coalesce(
            func.sum(Medicine.quantity * Medicine.price), 0
        )
    ).scalar()

    low_stock = Medicine.query.filter(
        Medicine.quantity <= Medicine.minimum_stock
    ).count()

    expired = Medicine.query.filter(
        Medicine.expiry_date < today
    ).count()

    recent_transactions = (
        StockTransaction.query
        .order_by(StockTransaction.created_at.desc())
        .limit(8)
        .all()
    )

    return render_template(
        "dashboard.html",
        total_medicines=total_medicines,
        total_stock=total_units,
        total_inventory_value=total_inventory_value,
        low_stock_count=low_stock,
        expired_count=expired,
        recent_transactions=recent_transactions
    )


# --------------------------------------------------
# MEDICINE INVENTORY
# --------------------------------------------------

@app.route("/medicines")
@login_required
def medicines():

    search = request.args.get("search", "").strip()

    query = Medicine.query

    if search:
        query = query.filter(
            Medicine.name.ilike(f"%{search}%")
            | Medicine.batch_number.ilike(f"%{search}%")
        )

    medicine_list = query.order_by(Medicine.name).all()

    return render_template(
        "medicines.html",
        medicines=medicine_list,
        search=search,
        today=date.today(),
        timedelta=timedelta
    )


# --------------------------------------------------
# ADD MEDICINE
# --------------------------------------------------

@app.route("/medicines/add", methods=["GET", "POST"])
@login_required
def add_medicine():

    if request.method == "POST":

        try:
            name = request.form.get("name", "").strip()
            category = request.form.get("category", "").strip()
            batch_number = request.form.get("batch_number", "").strip()

            quantity = int(request.form.get("quantity", 0))
            minimum_stock = int(request.form.get("minimum_stock", 10))
            price = float(request.form.get("price", 0))

            expiry_date = datetime.strptime(
                request.form.get("expiry_date", ""),
                "%Y-%m-%d"
            ).date()

            if not all([name, category, batch_number]):
                raise ValueError("All medicine details are required.")

            if quantity < 0 or minimum_stock < 0 or price < 0:
                raise ValueError("Values cannot be negative.")

            if Medicine.query.filter_by(
                batch_number=batch_number
            ).first():
                raise ValueError("This batch number already exists.")

            medicine = Medicine(
                name=name,
                category=category,
                batch_number=batch_number,
                quantity=quantity,
                minimum_stock=minimum_stock,
                price=price,
                expiry_date=expiry_date
            )

            db.session.add(medicine)
            db.session.flush()

            if quantity > 0:
                transaction = StockTransaction(
                    medicine_id=medicine.id,
                    transaction_type="IN",
                    quantity=quantity
                )

                db.session.add(transaction)

            db.session.commit()

            flash("Medicine added successfully.", "success")

            return redirect(url_for("medicines"))

        except (ValueError, TypeError) as error:

            db.session.rollback()

            flash(str(error), "danger")

        except IntegrityError:

            db.session.rollback()

            flash("This batch number already exists.", "danger")

    return render_template(
        "medicine_form.html",
        medicine=None
    )


# --------------------------------------------------
# EDIT MEDICINE
# --------------------------------------------------

@app.route(
    "/medicines/edit/<int:medicine_id>",
    methods=["GET", "POST"]
)
@login_required
def edit_medicine(medicine_id):

    medicine = db.get_or_404(Medicine, medicine_id)

    if request.method == "POST":

        try:
            name = request.form.get("name", "").strip()
            category = request.form.get("category", "").strip()
            batch_number = request.form.get("batch_number", "").strip()

            quantity = int(request.form.get("quantity", 0))
            minimum_stock = int(request.form.get("minimum_stock", 10))
            price = float(request.form.get("price", 0))

            expiry_date = datetime.strptime(
                request.form.get("expiry_date", ""),
                "%Y-%m-%d"
            ).date()

            if not all([name, category, batch_number]):
                raise ValueError("All medicine details are required.")

            if quantity < 0 or minimum_stock < 0 or price < 0:
                raise ValueError("Values cannot be negative.")

            duplicate = Medicine.query.filter(
                Medicine.batch_number == batch_number,
                Medicine.id != medicine.id
            ).first()

            if duplicate:
                raise ValueError("This batch number is already used.")

            difference = quantity - medicine.quantity

            medicine.name = name
            medicine.category = category
            medicine.batch_number = batch_number
            medicine.quantity = quantity
            medicine.minimum_stock = minimum_stock
            medicine.price = price
            medicine.expiry_date = expiry_date

            if difference > 0:
                transaction_type = "IN"
            elif difference < 0:
                transaction_type = "OUT"
            else:
                transaction_type = None

            if transaction_type:
                transaction = StockTransaction(
                    medicine_id=medicine.id,
                    transaction_type=transaction_type,
                    quantity=abs(difference)
                )

                db.session.add(transaction)

            db.session.commit()

            flash("Medicine updated successfully.", "success")

            return redirect(url_for("medicines"))

        except (ValueError, TypeError) as error:

            db.session.rollback()

            flash(str(error), "danger")

        except IntegrityError:

            db.session.rollback()

            flash("This batch number already exists.", "danger")

    return render_template(
        "medicine_form.html",
        medicine=medicine
    )


# --------------------------------------------------
# DELETE MEDICINE
# --------------------------------------------------

@app.route(
    "/medicines/delete/<int:medicine_id>",
    methods=["POST"]
)
@login_required
def delete_medicine(medicine_id):

    medicine = db.get_or_404(Medicine, medicine_id)

    StockTransaction.query.filter_by(
        medicine_id=medicine.id
    ).delete()

    db.session.delete(medicine)
    db.session.commit()

    flash("Medicine deleted successfully.", "success")

    return redirect(url_for("medicines"))


# --------------------------------------------------
# STOCK IN AND STOCK OUT
# --------------------------------------------------

@app.route(
    "/stock/<int:medicine_id>",
    methods=["POST"]
)
@login_required
def update_stock(medicine_id):

    medicine = db.get_or_404(Medicine, medicine_id)

    try:
        action = request.form.get("action", "").lower()

        quantity = int(request.form.get("quantity", 0))

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        if action == "in":

            medicine.quantity += quantity
            transaction_type = "IN"

        elif action == "out":

            if quantity > medicine.quantity:
                raise ValueError("Not enough stock available.")

            medicine.quantity -= quantity
            transaction_type = "OUT"

        else:
            raise ValueError("Invalid stock action.")

        transaction = StockTransaction(
            medicine_id=medicine.id,
            transaction_type=transaction_type,
            quantity=quantity
        )

        db.session.add(transaction)
        db.session.commit()

        flash("Stock updated successfully.", "success")

    except (ValueError, TypeError) as error:

        db.session.rollback()

        flash(str(error), "danger")

    return redirect(url_for("medicines"))


# --------------------------------------------------
# MEDICINE ALERTS
# --------------------------------------------------

@app.route("/alerts")
@login_required
def alerts():

    today = date.today()
    upcoming_limit = today + timedelta(days=30)

    expired_medicines = Medicine.query.filter(
        Medicine.expiry_date < today
    ).all()

    expiring_medicines = Medicine.query.filter(
        Medicine.expiry_date >= today,
        Medicine.expiry_date <= upcoming_limit
    ).all()

    low_stock_medicines = Medicine.query.filter(
        Medicine.quantity <= Medicine.minimum_stock
    ).all()

    return render_template(
        "alerts.html",
        expired_medicines=expired_medicines,
        expiring_medicines=expiring_medicines,
        low_stock_medicines=low_stock_medicines
    )


# --------------------------------------------------
# TRANSACTION HISTORY
# --------------------------------------------------

@app.route("/transactions")
@login_required
def transactions():

    records = (
        StockTransaction.query
        .order_by(StockTransaction.created_at.desc())
        .all()
    )

    return render_template(
        "transactions.html",
        transactions=records
    )


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.route("/health")
def health():

    try:
        db.session.execute(text("SELECT 1"))

        return jsonify({
            "status": "healthy",
            "application": "MedStock",
            "database": "connected"
        }), 200

    except Exception:

        db.session.rollback()

        return jsonify({
            "status": "unhealthy",
            "application": "MedStock",
            "database": "disconnected"
        }), 503


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5001)),
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true"
    )
