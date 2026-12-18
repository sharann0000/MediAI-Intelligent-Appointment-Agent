
from app.database.client import supabase


def test_connection():
    try:
        response = (
            supabase
            .table("silver_doctors")
            .select("doctor_id, doctor_name, specialty")
            .limit(5)
            .execute()
        )

        print("Supabase connection successful!")
        print("\nDoctor records:")

        for doctor in response.data:
            print(doctor)

        print("\nTotal records returned:", len(response.data))

    except Exception as error:
        print("Supabase connection failed:")
        print(error)


if __name__ == "__main__":
    test_connection()
