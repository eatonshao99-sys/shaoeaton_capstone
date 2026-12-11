"""Plain names for the 40 large regions (1x1 degree cells with 100+ usable ZCTAs).

Each name is the main place inside the cell. A cell "LAT LON" covers LAT to LAT+1 degrees north
and LON to LON+1 degrees east (so "41 -88" is 41-42 N, 88-87 W). Every name was checked two ways
(10 Dec 2026): the city's coordinates fall inside the cell, and the ZIP prefixes and states of the
cell's own ZCTAs in output/walkshare_zcta.csv match (e.g. "41 -88": 158 IL + 39 IN ZCTAs, top
prefixes 606 Chicago and 463 Gary). Grid cells do not follow city limits, so a name says what a
cell mostly holds, not its boundary. Used by chart_code/chart3_large_regions.py and story/interactive.py.
"""

NAMES = {
    "40 -74": "New York City & Long Island",          # NYC 164, Long Island 105, Westchester 21, NJ 19 ZCTAs
    "42 -75": "Catskills & central upstate NY",
    "42 -89": "NW Chicago suburbs & SE Wisconsin",
    "40 -82": "Canton & east-central Ohio",
    "37 -82": "Southern West Virginia (Beckley)",
    "42 -79": "Buffalo",
    "39 -85": "Cincinnati",
    "41 -89": "Chicago west suburbs (Aurora, Joliet)",
    "41 -74": "Westchester & SW Connecticut",
    "41 -82": "Cleveland",
    "38 -82": "Charleston, WV",
    "33 -118": "Orange County & Inland Empire",
    "28 -82": "Orlando",
    "39 -78": "Frederick, MD & DC's NW suburbs",
    "41 -75": "Lower Hudson Valley & NW New Jersey",
    "42 -74": "Albany",
    "42 -84": "Detroit",
    "44 -94": "Minneapolis-St Paul",
    "39 -95": "Kansas City",
    "27 -83": "Tampa Bay",
    "40 -75": "Northern & central NJ, Staten Island",
    "38 -122": "Sacramento",
    "39 -76": "Philadelphia's NJ & Delaware suburbs",  # Philadelphia itself is in PA, which is missing
    "32 -97": "Dallas",
    "45 -123": "Portland, OR",
    "37 -123": "San Francisco Bay Area",
    "42 -73": "Springfield, MA & western New England",
    "39 -77": "Baltimore",
    "41 -84": "Toledo",
    "34 -119": "Los Angeles",
    "29 -96": "Houston",
    "41 -88": "Chicago",
    "38 -91": "St Louis",
    "33 -85": "Atlanta",
    "47 -123": "Seattle",
    "41 -72": "Providence",
    "41 -73": "Hartford & New Haven",
    "38 -77": "Annapolis & Prince George's County, MD",
    "38 -78": "Washington, DC & Northern Virginia",
    "42 -72": "Boston & Worcester",
}


def coords(cell):
    """'41 -88' -> '41°N 88°W' (the cell's south-west corner)."""
    lat, lon = (int(v) for v in cell.split())
    return f"{abs(lat)}°{'N' if lat >= 0 else 'S'} {abs(lon)}°{'W' if lon < 0 else 'E'}"
