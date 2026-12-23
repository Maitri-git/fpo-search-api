
import random
from faker import Faker
from sqlalchemy import func, select

from app.database import engine
from app.models import FPO

fake = Faker("en_IN")

TARGET_RECORDS = 100_000
BATCH_SIZE = 5_000

locations = {
    "Gujarat": ["Ahmedabad", "Surat", "Rajkot", "Vadodara"],
    "Maharashtra": ["Pune", "Nashik", "Nagpur", "Kolhapur"],
    "Rajasthan": ["Jaipur", "Jodhpur", "Udaipur", "Kota"],
    "Madhya Pradesh": ["Indore", "Bhopal", "Ujjain", "Gwalior"],
    "Karnataka": ["Mysuru", "Bengaluru", "Belagavi", "Dharwad"],
    "Punjab": ["Ludhiana", "Amritsar", "Patiala", "Bathinda"],
    "Uttar Pradesh": ["Lucknow", "Agra", "Kanpur", "Varanasi"],
    "Haryana": ["Hisar", "Rohtak", "Karnal", "Panipat"],
}

crops = [
    "Wheat", "Rice", "Cotton", "Sugarcane",
    "Maize", "Groundnut", "Soybean", "Millets",
    "Pulses", "Mustard", "Vegetables", "Mango"
]


def generate_records(start, count):
    records = []

    for number in range(start, start + count):
        state = random.choice(list(locations.keys()))
        district = random.choice(locations[state])
        crop = random.choice(crops)

        records.append({
            "name": f"{fake.company()} Farmers Producer Organisation",
            "registration_number": f"FPO-SYN-{number:06d}",
            "state": state,
            "district": district,
            "village": fake.city(),
            "primary_crop": crop,
            "member_count": random.randint(50, 2000),
            "description": (
                f"A synthetic farmer producer organisation "
                f"working with {crop} production in {district}, "
                f"{state}. Supports farmers through cultivation, "
                f"marketing and agricultural activities."
            ),
        })

    return records


def main():
    with engine.connect() as connection:
        existing = connection.execute(
            select(func.count()).select_from(FPO)
        ).scalar_one()

    if existing >= TARGET_RECORDS:
        print(f"Database already contains {existing} records.")
        return

    remaining = TARGET_RECORDS - existing
    print(f"Existing records: {existing}")
    print(f"Generating {remaining} more records...")

    next_number = existing + 1

    with engine.begin() as connection:
        while remaining > 0:
            batch_count = min(BATCH_SIZE, remaining)

            records = generate_records(
                next_number, batch_count
            )

            connection.execute(FPO.__table__.insert(), records)

            next_number += batch_count
            remaining -= batch_count

            print(
                f"Inserted {next_number - 1} records..."
            )

    print("Data generation completed successfully!")


if __name__ == "__main__":
    main()
