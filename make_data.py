"""Creates hotel.db: a made-up hotel with 20 rooms and three months of invented bookings."""
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB = Path(__file__).with_name("hotel.db")

TABLES = """
CREATE TABLE rooms        (number INTEGER PRIMARY KEY, type TEXT, base_rate REAL);
CREATE TABLE reservations (code TEXT PRIMARY KEY, guest TEXT, room INTEGER REFERENCES rooms(number),
                           check_in TEXT, check_out TEXT, nights INTEGER, rate REAL, channel TEXT, status TEXT);
CREATE TABLE hotel_info   (topic TEXT PRIMARY KEY, answer TEXT);
CREATE TABLE tasks        (id INTEGER PRIMARY KEY, reservation TEXT, team TEXT, description TEXT);
"""

INFO = {
    "breakfast": "Breakfast is served from 07:00 to 10:30 on the ground floor. It costs 14 euros per person.",
    "check_in": "Check-in starts at 15:00. The front desk is open 24 hours.",
    "check_out": "Check-out is until 11:00. Bags can stay at the front desk until 20:00.",
    "parking": "There are 12 parking spaces, 22 euros per night. Spaces cannot be reserved.",
    "pets": "One pet up to 10 kg is welcome, 15 euros per stay.",
    "wifi": "Wi-Fi is free in the whole building. The network name and password are on the room card.",
}


def build(path=DB, seed=7):
    path.unlink(missing_ok=True)
    rnd = random.Random(seed)  # same seed, same data: results can be compared between runs
    db = sqlite3.connect(path)
    db.executescript(TABLES)
    db.executemany("INSERT INTO hotel_info VALUES (?, ?)", INFO.items())

    kinds = {"single": 85.0, "double": 120.0, "family": 175.0}
    rooms = [(floor * 100 + n, kind, kinds[kind])
             for floor in (1, 2) for n, kind in enumerate(["single"] * 3 + ["double"] * 5 + ["family"] * 2, 1)]
    db.executemany("INSERT INTO rooms VALUES (?, ?, ?)", rooms)

    code = 1000
    for number, _, base in rooms:
        day = date(2026, 9, 1) + timedelta(days=rnd.randint(0, 5))
        while day < date(2026, 11, 28):
            nights = rnd.choice([1, 2, 2, 3, 3, 4, 7])
            out = min(day + timedelta(days=nights), date(2026, 12, 1))
            nights = (out - day).days
            code += 1
            weekend = 1.15 if day.weekday() in (4, 5) else 1.0
            rate = round(base * weekend * rnd.uniform(0.85, 1.2), 2)
            status = "cancelled" if rnd.random() < 0.12 else "confirmed"
            channel = rnd.choice(["Direct", "Booking.com", "Booking.com", "Airbnb", "Expedia"])
            db.execute("INSERT INTO reservations VALUES (?,?,?,?,?,?,?,?,?)",
                       (f"R{code}", f"Guest {code}", number, day.isoformat(), out.isoformat(),
                        nights, rate, channel, status))
            day = out + timedelta(days=rnd.choice([0, 0, 1, 1, 2, 4]))
    db.commit()
    db.close()


if __name__ == "__main__":
    build()
    print("hotel.db created")
