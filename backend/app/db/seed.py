from sqlalchemy.orm import Session

from app.models.hcp import HCP


def seed_hcps(db: Session) -> None:
    if db.query(HCP).count() > 0:
        return

    db.add_all(
        [
            HCP(
                name="Dr. Aisha Mehta",
                specialty="Cardiology",
                institution="Metro Heart Institute",
                territory="Mumbai Central",
                segment="KOL",
            ),
            HCP(
                name="Dr. Rohan Kapoor",
                specialty="Endocrinology",
                institution="Northside Medical Centre",
                territory="Delhi NCR",
                segment="High Value",
            ),
            HCP(
                name="Dr. Neha Iyer",
                specialty="Internal Medicine",
                institution="CareWell Hospital",
                territory="Bengaluru East",
                segment="Core",
            ),
            HCP(
                name="Dr. Smith",
                specialty="Oncology",
                institution="City Medical Center",
                territory="North Region",
                segment="KOL",
            ),
        ]
    )
    db.commit()
