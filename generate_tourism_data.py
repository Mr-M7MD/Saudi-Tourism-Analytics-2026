import csv
import random
from datetime import datetime, timedelta

destinations = ["AlUla", "Riyadh", "Jeddah", "NEOM", "Abha"]
packages = ["Luxury Desert Camp", "5-Star Hotel", "Adventure Tour", "Historical Tour"]
nationalities = ["Saudi", "GCC", "International"]

def is_eid(d):
    eid_ranges = [
        (datetime(2024, 4, 8), datetime(2024, 4, 14)),
        (datetime(2024, 6, 14), datetime(2024, 6, 21)),
        (datetime(2025, 3, 28), datetime(2025, 4, 5)),
        (datetime(2025, 6, 5), datetime(2025, 6, 11)),
        (datetime(2026, 3, 19), datetime(2026, 3, 25)),
        (datetime(2026, 5, 25), datetime(2026, 5, 31)),
    ]
    for start, end in eid_ranges:
        if start <= d <= end:
            return True
    return False

def generate_date():
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2026, 12, 31)
    
    while True:
        days_between = (end_date - start_date).days
        random_days = random.randrange(days_between)
        d = start_date + timedelta(days=random_days)
        
        weight = 1.0
        if d.month in [10, 11, 12, 1, 2, 3]:
            weight += 2.0  # Winter peak
        if is_eid(d):
            weight += 3.0  # Eid peak
            
        if random.random() < (weight / 6.0):
            return d

data = []
for _ in range(5000):
    date = generate_date()
    destination = random.choice(destinations)
    package = random.choice(packages)
    nationality = random.choice(nationalities)
    
    event = "None"
    if destination == "Riyadh" and date.month in [10, 11, 12, 1, 2, 3]:
        if random.random() < 0.7: event = "Riyadh Season"
    elif destination == "AlUla" and date.month in [12, 1, 2]:
        if random.random() < 0.5: event = "Winter at Tantora"
        elif random.random() < 0.3: event = "AlUla Skies"
    elif destination == "Jeddah":
        if random.random() < 0.2: event = "Jeddah Yacht Club"
        
    guests = random.randint(1, 10)
    
    base_price = {"Luxury Desert Camp": 1500, "5-Star Hotel": 1000, "Adventure Tour": 500, "Historical Tour": 300}
    
    multiplier = 1.0
    if date.month in [10, 11, 12, 1, 2, 3]: multiplier *= 1.3
    if is_eid(date): multiplier *= 1.5
    
    revenue = round(base_price[package] * guests * multiplier * random.uniform(0.9, 1.2), 2)
    
    data.append([
        date.strftime("%Y-%m-%d"),
        destination,
        package,
        nationality,
        event,
        guests,
        revenue
    ])

data.sort(key=lambda x: x[0])

with open("c:/Users/ِِACER/New P/saudi_tourism_2026.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Booking Date", "Destination", "Package Type", "Visitor Nationality", "Season/Event", "Number of Guests", "Revenue"])
    writer.writerows(data)

print("CSV generated successfully.")
