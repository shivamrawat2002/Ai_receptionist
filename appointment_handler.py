import json, os

def save_appointment(name, email):
    os.makedirs("data", exist_ok=True)
    file = "data/appointments.json"
    data = []
    if os.path.exists(file):
        with open(file, "r") as f:
            try:
                data = json.load(f)
            except:
                data = []
    data.append({"name": name, "email": email})
    with open(file, "w") as f:
        json.dump(data, f, indent=2)
    print(f"✅ Appointment saved for {name} ({email})")
