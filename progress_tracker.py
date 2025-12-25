import json
import os

DATA_FILE = "progress.json"

def load_progress():
    """
    Load progress from JSON file.
    If no file exists, return an empty progress structure.
    """
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    else:
        return {"mistakes": {}}


def save_mistake(topic):
    """
    Record a mistake for a given topic.
    Increases the count each time a user gets a question wrong.
    """
    data = load_progress()
    data["mistakes"][topic] = data["mistakes"].get(topic, 0) + 1

    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)
    print(f"❌ Recorded mistake for topic: {topic}")


def view_progress():
    """
    Display current progress (topics and mistake counts).
    """
    data = load_progress()
    if not data["mistakes"]:
        print("✅ No mistakes recorded yet!")
        return
    print("\n📊 Current Learning Progress:")
    for topic, count in data["mistakes"].items():
        print(f"  - {topic}: {count} mistakes")


# 🧪 Test this file directly
if __name__ == "__main__":
    print("🧠 Progress Tracker Test")
    save_mistake("Loops in Python")
    save_mistake("Data Structures")
    view_progress()
