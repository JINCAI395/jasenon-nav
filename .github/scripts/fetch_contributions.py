"""Build the navigation card from the same day levels shown on the public profile."""
from datetime import date, timedelta
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from urllib.request import urlopen
from urllib.error import URLError


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        cell = dict(attrs)
        if tag == "td" and "data-date" in cell and "data-level" in cell:
            day = date.fromisoformat(cell["data-date"])
            level = int(cell["data-level"])
            if level not in range(5):
                raise ValueError("Invalid contribution level")
            self.days[day] = level

    def snapshot(self):
        # Twelve Sunday-starting columns including this week. Future cells stay empty.
        end = max(self.days)
        start = end - timedelta(days=77 + (end.weekday() + 1) % 7)
        return {
            "start": start.isoformat(),
            "end": end.isoformat(),
            "levels": [self.days[start + timedelta(days=i)] for i in range((end - start).days + 1)],
        }


if __name__ == "__main__":
    try:
        calendar = Calendar()
        if len(sys.argv) > 1:
            calendar.feed(Path(sys.argv[1]).read_text())
        else:
            with urlopen("https://github.com/users/JINCAI395/contributions", timeout=15) as response:
                calendar.feed(response.read().decode())
        data = calendar.snapshot()
        print("GitHub contribution calendar", data["start"], data["end"])
        Path("calendar.json").write_text(json.dumps(data) + "\n")
    except (URLError, TimeoutError, KeyError, ValueError) as error:
        # Keep the dated snapshot in the repository when GitHub is unavailable.
        print("::warning::Using bundled contribution calendar", error)
