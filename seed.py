
from datetime import date

from app import app
from models import db, Medicine, StockTransaction


# 99 sample medicine batches.
# Your existing Paracetamol batch (PCM001) is preserved.

medicine_data = [

    # 1–11: Pain relief and fever
    ("Paracetamol 500mg", "Tablet", 20),
    ("Dolo 650", "Tablet", 30),
    ("Ibuprofen 400mg", "Tablet", 25),
    ("Diclofenac", "Tablet", 45),
    ("Naproxen", "Tablet", 55),
    ("Aspirin", "Tablet", 18),
    ("Aceclofenac", "Tablet", 40),
    ("Etoricoxib", "Tablet", 65),
    ("Mefenamic Acid", "Tablet", 35),
    ("Ketorolac", "Tablet", 50),
    ("Paracetamol Suspension", "Syrup", 55),

    # 12–22: Allergy and respiratory
    ("Cetirizine", "Tablet", 20),
    ("Levocetirizine", "Tablet", 25),
    ("Fexofenadine", "Tablet", 45),
    ("Loratadine", "Tablet", 30),
    ("Montelukast", "Tablet", 65),
    ("Salbutamol Inhaler", "Inhaler", 150),
    ("Budesonide Inhaler", "Inhaler", 220),
    ("Ambroxol Syrup", "Syrup", 80),
    ("Dextromethorphan Syrup", "Syrup", 90),
    ("Guaifenesin Syrup", "Syrup", 75),
    ("Chlorpheniramine", "Tablet", 15),

    # 23–33: Gastric and digestive
    ("Pantoprazole", "Tablet", 40),
    ("Omeprazole", "Capsule", 45),
    ("Rabeprazole", "Tablet", 55),
    ("Esomeprazole", "Tablet", 60),
    ("Famotidine", "Tablet", 25),
    ("Antacid Suspension", "Syrup", 70),
    ("Oral Rehydration Salts", "Powder", 15),
    ("Lactulose Syrup", "Syrup", 110),
    ("Domperidone", "Tablet", 25),
    ("Ondansetron", "Tablet", 35),
    ("Metoclopramide", "Tablet", 30),

    # 34–44: Antibiotic and antifungal medicines
    ("Amoxicillin", "Capsule", 55),
    ("Azithromycin", "Tablet", 90),
    ("Cefixime", "Tablet", 75),
    ("Cephalexin", "Capsule", 70),
    ("Doxycycline", "Capsule", 65),
    ("Ciprofloxacin", "Tablet", 45),
    ("Metronidazole", "Tablet", 30),
    ("Amoxicillin Clavulanate", "Tablet", 95),
    ("Cefuroxime", "Tablet", 85),
    ("Clindamycin", "Capsule", 80),
    ("Fluconazole", "Tablet", 75),

    # 45–55: Common chronic-care medicines
    ("Metformin", "Tablet", 35),
    ("Glimepiride", "Tablet", 30),
    ("Sitagliptin", "Tablet", 120),
    ("Amlodipine", "Tablet", 40),
    ("Telmisartan", "Tablet", 55),
    ("Losartan", "Tablet", 50),
    ("Atenolol", "Tablet", 25),
    ("Metoprolol", "Tablet", 35),
    ("Atorvastatin", "Tablet", 75),
    ("Rosuvastatin", "Tablet", 85),
    ("Clopidogrel", "Tablet", 65),

    # 56–66: Vitamins and supplements
    ("Vitamin C", "Tablet", 50),
    ("Vitamin D3", "Capsule", 95),
    ("Vitamin B Complex", "Tablet", 60),
    ("Vitamin B12", "Tablet", 45),
    ("Calcium Carbonate", "Tablet", 80),
    ("Ferrous Sulphate", "Tablet", 40),
    ("Folic Acid", "Tablet", 25),
    ("Zinc Tablets", "Tablet", 35),
    ("Magnesium Tablets", "Tablet", 70),
    ("Multivitamin Tablets", "Tablet", 100),
    ("Calcium and Vitamin D3", "Tablet", 90),

    # 67–77: Skin and topical medicines
    ("Clotrimazole Cream", "Cream", 55),
    ("Miconazole Cream", "Cream", 65),
    ("Terbinafine Cream", "Cream", 75),
    ("Hydrocortisone Cream", "Cream", 60),
    ("Betamethasone Cream", "Cream", 70),
    ("Mupirocin Ointment", "Ointment", 90),
    ("Povidone Iodine Solution", "Solution", 85),
    ("Chlorhexidine Solution", "Solution", 70),
    ("Calamine Lotion", "Lotion", 65),
    ("Permethrin Cream", "Cream", 80),
    ("Acyclovir Cream", "Cream", 95),

    # 78–88: Eye, ear and nasal medicines
    ("Carboxymethylcellulose Eye Drops", "Drops", 90),
    ("Timolol Eye Drops", "Drops", 85),
    ("Ciprofloxacin Eye Drops", "Drops", 75),
    ("Ofloxacin Eye Drops", "Drops", 80),
    ("Olopatadine Eye Drops", "Drops", 110),
    ("Xylometazoline Nasal Drops", "Drops", 45),
    ("Saline Nasal Spray", "Spray", 80),
    ("Ofloxacin Ear Drops", "Drops", 75),
    ("Clotrimazole Ear Drops", "Drops", 65),
    ("Artificial Tears", "Drops", 95),
    ("Povidone Iodine Gargle", "Solution", 90),

    # 89–99: Injectable medicines and IV fluids
    ("Insulin", "Injection", 250),
    ("Diclofenac Injection", "Injection", 60),
    ("Ondansetron Injection", "Injection", 45),
    ("Ceftriaxone Injection", "Injection", 90),
    ("Vitamin B12 Injection", "Injection", 110),
    ("Tetanus Toxoid Injection", "Injection", 35),
    ("Normal Saline", "IV Fluid", 45),
    ("Dextrose IV Solution", "IV Fluid", 60),
    ("Ringer Lactate", "IV Fluid", 55),
    ("Adrenaline Injection", "Injection", 40),
    ("Hydrocortisone Injection", "Injection", 70),
]


def seed_database():

    with app.app_context():

        # Verify that the list contains exactly 99 records.
        if len(medicine_data) != 99:
            raise ValueError(
                f"Expected 99 medicines, found {len(medicine_data)}"
            )

        # Remove only the old automatically generated MS001–MS099
        # demo batches and their associated transactions.
        old_batch_numbers = [
            f"MS{i:03d}" for i in range(1, 100)
        ]

        old_medicines = Medicine.query.filter(
            Medicine.batch_number.in_(old_batch_numbers)
        ).all()

        old_ids = [medicine.id for medicine in old_medicines]

        if old_ids:
            StockTransaction.query.filter(
                StockTransaction.medicine_id.in_(old_ids)
            ).delete(synchronize_session=False)

            Medicine.query.filter(
                Medicine.id.in_(old_ids)
            ).delete(synchronize_session=False)

            db.session.commit()

        # Add the new 99 medicine batches.
        for index, record in enumerate(medicine_data, start=1):

            name, category, price = record

            batch_number = f"MS{index:03d}"

            # Different quantities for inventory demonstrations.
            quantities = [5, 8, 12, 20, 35, 50, 75, 100, 150, 200]
            minimum_stocks = [10, 15, 20, 25, 30]

            quantity = quantities[(index - 1) % len(quantities)]
            minimum_stock = minimum_stocks[
                (index - 1) % len(minimum_stocks)
            ]

            # Include expired and near-expiry examples.
            if index == 1:
                expiry_date = date(2026, 11, 20)
            elif index == 2:
                expiry_date = date(2026, 12, 20)
            else:
                month = ((index - 3) % 12) + 1
                day = ((index * 3) % 27) + 1
                expiry_date = date(2027, month, day)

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

            # Record the initial stock entry.
            transaction = StockTransaction(
                medicine_id=medicine.id,
                transaction_type="IN",
                quantity=quantity
            )

            db.session.add(transaction)

        db.session.commit()

        print("\n========== MEDSTOCK DATABASE ==========")
        print("Database seeding completed successfully!")
        print(f"New medicine batches: {len(medicine_data)}")
        print(f"Total medicine batches: {Medicine.query.count()}")
        print("Original PCM001 Paracetamol record preserved.")
        print("=======================================")


if __name__ == "__main__":
    seed_database()
