from openpyxl import load_workbook

from app.database import SessionLocal
from app.models.procurement_center import ProcurementCenter


EXCEL_FILE = "data/rajgarh_procurement_centers_50_audited.xlsx"


def seed_centers():

    workbook = load_workbook(
        EXCEL_FILE,
        data_only=True
    )

    sheet = workbook["Procurement_Centers"]

    db = SessionLocal()

    try:

        for row in sheet.iter_rows(
            min_row=2,
            values_only=True
        ):

            (
                excel_id,
                district,
                tehsil,
                society_name,
                center_number,
                crop,
                center_type,
                center_location,
                season_year,
                data_source,
                audit_status
            ) = row

            # Prevent duplicate insertion
            existing_center = db.query(
                ProcurementCenter
            ).filter(

                ProcurementCenter.district == district,

                ProcurementCenter.tehsil == tehsil,

                ProcurementCenter.society_name == society_name,

                ProcurementCenter.center_number == center_number,

                ProcurementCenter.crop == crop,

                ProcurementCenter.center_location == center_location

            ).first()


            if existing_center:
                continue


            center = ProcurementCenter(

                district=district,

                tehsil=tehsil,

                society_name=society_name,

                center_number=center_number,

                crop=crop,

                center_type=center_type,

                center_location=center_location,

                season_year=season_year,

                data_source=data_source
            )

            db.add(center)


        db.commit()

        print("Procurement centers seeded successfully!")

    except Exception as e:

        db.rollback()

        print("Error:", e)

    finally:

        db.close()


if __name__ == "__main__":
    seed_centers()