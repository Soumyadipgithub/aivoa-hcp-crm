from .db import engine, SessionLocal, Base
from .models import HCP

SAMPLE_HCPS = [
    ("Dr. John Smith", "Oncology", "Mumbai"),
    ("Dr. Priya Sharma", "Cardiology", "Delhi"),
    ("Dr. Rahul Mehta", "Endocrinology", "Bangalore"),
    ("Dr. Anita Desai", "Pediatrics", "Chennai"),
    ("Dr. John Doe", "General Medicine", "Pune"),
    ("Dr. Karan Patel", "Neurology", "Hyderabad"),
    ("Dr. Meera Iyer", "Dermatology", "Kolkata"),
    ("Dr. Sanjay Gupta", "Oncology", "Mumbai"),
    ("Dr. Lisa Fernandes", "Gynaecology", "Goa"),
    ("Dr. Arjun Rao", "Orthopaedics", "Bangalore"),
]


def run():
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        if db.query(HCP).count() == 0:
            for n, s, c in SAMPLE_HCPS:
                db.add(HCP(name=n, specialty=s, city=c))
            db.commit()
            print(f"Seeded {len(SAMPLE_HCPS)} HCPs.")
        else:
            print("HCPs already seeded.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
