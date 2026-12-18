
from app.agents.graph import appointment_graph


def main():

    config = {
        "configurable": {
            "thread_id": "patient-demo-001"
        }
    }

    print("MediAI Appointment Agent")
    print("Type 'exit' to end the conversation.\n")

    while True:

        patient_input = input("Patient: ").strip()

        if patient_input.lower() == "exit":
            break

        if not patient_input:
            continue

        try:
            # Send only the new message.
            # LangGraph retrieves previous state using thread_id.
            result = appointment_graph.invoke(
                {"patient_message": patient_input},
                config=config
            )

            print("\nMediAI:", result["response"])
            print("Detected specialty:", result["specialty"])
            print()

        except Exception as error:
            print("\nMediAI: I'm temporarily unable to process that.")
            print("Technical error:", error)
            print("Please try again.\n")


if __name__ == "__main__":
    main()
