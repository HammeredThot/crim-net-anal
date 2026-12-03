import csv
import json
from pathlib import Path

# Dataset directory
DATA_DIR = Path(__file__).resolve().parent / "data"


# Function to load CSV records
def load_csv(filename):
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        records = list(reader)

    return records

def find_person(records, person_id):
    for person in records:
        if person["id"] == person_id:
            return person

    return None

def analyze_calls(records, person_id):
    incoming = []
    outgoing = []

    for call in records:
        if call["caller"] == person_id:
            outgoing.append(call)

        if call["receiver"] == person_id:
            incoming.append(call)

    return incoming, outgoing

def get_unique_contacts(incoming, outgoing):
    contacts = set()

    for call in incoming:
        contacts.add(call["caller"])

    for call in outgoing:
        contacts.add(call["receiver"])

    return contacts

def export_summary(summary):
    output_path = DATA_DIR / "analysis_summary.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    return output_path

# Load datasets
try:
    persons = load_csv("persons.csv")
    calls = load_csv("calls.csv")

except FileNotFoundError as error:
    print("Error: Required dataset is missing.")
    print("Missing file:", error.filename)
    exit(1)

except PermissionError:
    print("Error: Permission denied while accessing dataset.")
    exit(1)

except csv.Error as error:
    print("Error: Unable to process CSV file.")
    print(error)
    exit(1)

# Display dataset information
print("Investigation Record Analyzer")
print("-----------------------------")
print("Total persons:", len(persons))
print("Total calls:", len(calls))

# Display person records
print("\nPerson records:")

for person in persons:
    print(person["id"], "-", person["name"])

# Search for a person
search_id = input("\nEnter person ID: ").strip().upper()

result = find_person(persons, search_id)

if result is not None:
    print("\nPerson found:")
    print("ID:", result["id"])
    print("Name:", result["name"])
    print("Age:", result["age"])
    print("City:", result["city"])
        # Analyze calls
    incoming_calls, outgoing_calls = analyze_calls(calls, search_id)

    print("\nIncoming calls:")

    for call in incoming_calls:
        print("From:", call["caller"],
              "| Duration:", call["duration"], "seconds")

    print("\nOutgoing calls:")

    for call in outgoing_calls:
        print("To:", call["receiver"],
              "| Duration:", call["duration"], "seconds")

    print("\nCall summary:")
    print("Incoming calls:", len(incoming_calls))
    print("Outgoing calls:", len(outgoing_calls))
    print("Total calls:", len(incoming_calls) + len(outgoing_calls))

        # Identify unique contacts
    contacts = get_unique_contacts(incoming_calls, outgoing_calls)

    contacts.discard(search_id)

    print("\nUnique contacts:")

    for contact_id in sorted(contacts):
        contact = find_person(persons, contact_id)

        if contact is not None:
            print(contact_id, "-", contact["name"])
        else:
            print(contact_id, "- Unknown person")

    print("\nTotal unique contacts:", len(contacts))

        # Prepare analysis summary
    summary = {
        "person": result,
        "incoming_calls": len(incoming_calls),
        "outgoing_calls": len(outgoing_calls),
        "total_calls": len(incoming_calls) + len(outgoing_calls),
        "unique_contacts": sorted(contacts),
        "total_unique_contacts": len(contacts)
    }

    # Export analysis summary
    output_file = export_summary(summary)

    print("\nAnalysis summary exported successfully.")
    print("Saved to:", output_file)

else:
    print("Person not found.")