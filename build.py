#!/usr/bin/env python3
"""
Gigra Game Portal - Static Site Generator

Reads universe data from JSON and generates the portal HTML.
"""

import json
from pathlib import Path
from datetime import datetime

PORTAL_DIR = Path(__file__).parent
DATA_DIR = PORTAL_DIR / "data"
TEMPLATE_FILE = PORTAL_DIR / "templates" / "index.html"
OUTPUT_FILE = PORTAL_DIR / "index.html"


def load_universes():
    """Load universe data from JSON file."""
    with open(DATA_DIR / "universes.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("universes", [])


def format_date(date_value):
    """Format a date for display."""
    if date_value is None:
        return None
    if isinstance(date_value, str):
        date_value = datetime.strptime(date_value, "%Y-%m-%d")
    return date_value.strftime("%b %Y")


def format_speed(speed):
    """Format speed values for display."""
    res = speed.get("resources", 1)
    infra = speed.get("infrastructure", 1)
    fleet = speed.get("fleet", 1)

    # If all speeds are the same, show single value
    if res == infra == fleet:
        return f"{res}x"
    # If res and infra are same but fleet differs
    if res == infra:
        return f"{res}x / Fleet {fleet}x"
    # Show all values
    return f"Res {res}x / Bau {infra}x / Fleet {fleet}x"


def get_status_label(universe):
    """Get the status label for a universe."""
    status = universe.get("status", "planned")
    if status == "online":
        return "Online"
    elif status == "offline":
        if universe.get("end_date"):
            return "Beendet"
        return "Offline"
    else:
        return "Geplant"


def generate_universe_card(universe):
    """Generate HTML for a single universe card."""
    uid = universe["id"]
    name = universe["name"]
    url = universe.get("url", "#")
    description = universe.get("description", "")
    status = universe.get("status", "planned")
    speed = universe.get("speed", {})
    start_date = universe.get("start_date")
    end_date = universe.get("end_date")

    # Status indicator
    status_class = "online" if status == "online" else "offline"
    card_class = "universe-card" if status == "online" else "universe-card coming-soon"

    # Speed display
    speed_display = format_speed(speed)

    # Date display
    if start_date:
        date_display = format_date(start_date)
        date_label = "Gestartet"
    else:
        date_display = "—"
        date_label = "Status"

    # Actions based on status
    if status == "online":
        actions = f'''
                    <div class="universe-actions">
                        <a href="{url}" class="btn btn-primary btn-small" target="_blank">Spielen</a>
                        <a href="{url}/register" class="btn btn-secondary btn-small" target="_blank">Registrieren</a>
                    </div>'''
    elif status == "offline" and end_date:
        actions = '''
                    <div class="universe-actions">
                        <span class="btn btn-disabled btn-small">Beendet</span>
                    </div>'''
    else:
        actions = '''
                    <div class="universe-actions">
                        <span class="btn btn-disabled btn-small">Demnächst</span>
                    </div>'''

    # Status row - show end date if ended, otherwise status
    if end_date:
        status_row = f'''
                        <div class="detail-row">
                            <span class="label">Beendet</span>
                            <span class="value">{format_date(end_date)}</span>
                        </div>'''
    elif start_date:
        status_row = f'''
                        <div class="detail-row">
                            <span class="label">{date_label}</span>
                            <span class="value">{date_display}</span>
                        </div>'''
    else:
        status_row = f'''
                        <div class="detail-row">
                            <span class="label">Status</span>
                            <span class="value">{get_status_label(universe)}</span>
                        </div>'''

    return f'''
                <div class="{card_class}">
                    <div class="universe-header">
                        <span class="universe-status {status_class}"></span>
                        <h3>{name}</h3>
                    </div>
                    <p class="universe-description">{description}</p>
                    <div class="universe-details">
                        <div class="detail-row">
                            <span class="label">Speed</span>
                            <span class="value">{speed_display}</span>
                        </div>{status_row}
                    </div>{actions}
                </div>'''


def generate_universes_section(universes):
    """Generate the complete universes section HTML."""
    # Sort: online first, then planned, then offline
    status_order = {"online": 0, "planned": 1, "offline": 2}
    sorted_universes = sorted(universes, key=lambda u: status_order.get(u.get("status", "planned"), 1))

    cards = "\n".join(generate_universe_card(u) for u in sorted_universes)

    return f'''    <!-- Universen Section -->
    <section id="universen" class="section">
        <div class="container">
            <h2 class="section-title neon-text">Universen</h2>
            <p class="section-intro">Wähle ein Universum und beginne deine Reise durch die Galaxie.</p>

            <div class="universe-grid">
{cards}
            </div>
        </div>
    </section>'''


def build():
    """Build the portal HTML from template and data."""
    universes = load_universes()

    # Read template
    with open(TEMPLATE_FILE, "r", encoding="utf-8") as f:
        template = f.read()

    # Generate universes section
    universes_html = generate_universes_section(universes)

    # Replace placeholder in template
    output = template.replace("{{UNIVERSES_SECTION}}", universes_html)

    # Write output
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(output)

    print(f"Generated {OUTPUT_FILE}")
    print(f"  - {len(universes)} universe(s) loaded")


if __name__ == "__main__":
    build()
