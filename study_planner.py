import random
import datetime
from typing import List, Dict

def extract_topics(text: str) -> List[str]:
    """
    Splits the extracted syllabus text into clean, meaningful lines.
    Removes empty or duplicate lines.
    Returns a list of unique topics.
    """
    lines = [line.strip() for line in text.split('\n') if len(line.strip()) > 5]
    seen = set()
    topics = []
    for line in lines:
        if line not in seen:
            topics.append(line)
            seen.add(line)
    return topics

def generate_study_plan(topics: List[str], days: int = 7) -> Dict[str, List[str]]:
    """
    Divides topics into daily chunks for a given number of days.
    Handles uneven division and empty topic lists.
    Returns a dictionary mapping day labels to topic lists.
    """
    if not topics:
        return {f"Day {i+1}": [] for i in range(days)}
    random.shuffle(topics)
    plan = {}
    per_day = len(topics) // days
    remainder = len(topics) % days
    start = 0
    for i in range(days):
        extra = 1 if i < remainder else 0
        end = start + per_day + extra
        plan[f"Day {i+1}"] = topics[start:end]
        start = end
    return plan

# 🧪 Test this file directly
if __name__ == "__main__":
    from syllabus_reader import extract_text_from_pdf
    text, error = extract_text_from_pdf("syllabus.pdf")
    if error:
        print(error)
    topics = extract_topics(text)
    plan = generate_study_plan(topics, days=7)
    print("\nYour 7-Day Study Plan:")
    for day, topics in plan.items():
        print(f"\n📘 {day}:")
        for t in topics:
            print("  -", t)
        if not topics:
            print("  (No topics assigned)")
