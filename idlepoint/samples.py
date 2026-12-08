"""Realistic sample businesses. Each loads with one click in the UI and
produces a complete assessment in demo mode, with no API key."""

SAMPLES = [
    {
        "id": "valley-freight",
        "label": "Valley Freight Brokers (logistics, 14 people)",
        "intake": {
            "business_name": "Valley Freight Brokers",
            "industry": "logistics",
            "employees": 14,
            "hourly_rate": 32,
            "description": "A small freight brokerage moving about 300 loads a month for regional manufacturers. A team of dispatchers and two office staff handle paperwork, billing and carrier communication.",
            "operations": "Booking loads, entering load details into our TMS, tracking shipments, processing carrier invoices and billing shippers.",
            "pain_points": "Carrier invoices pile up and billing goes out late. Staff re-enter the same load details in three places. The inbox is a mix of rate confirmations, tracking requests and invoices. Weekly margin reports take half a day in spreadsheets.",
            "software": "QuickBooks, Google Sheets, Gmail, a basic TMS",
            "tasks": [
                {"name": "Process carrier invoices", "minutes": 18, "per_week": 75},
                {"name": "Enter load details into the TMS (data entry)", "minutes": 6, "per_week": 90},
                {"name": "Build the weekly margin report", "minutes": 45, "per_week": 6},
                {"name": "Follow up on shipper leads and quote requests", "minutes": 10, "per_week": 40},
                {"name": "Sort and answer email", "minutes": 6, "per_week": 180},
            ],
        },
    },
    {
        "id": "brightpath-dental",
        "label": "Brightpath Dental (healthcare, 9 people)",
        "intake": {
            "business_name": "Brightpath Dental",
            "industry": "healthcare",
            "employees": 9,
            "hourly_rate": 28,
            "description": "A family dental practice with two dentists, three hygienists and a front desk team of three. About 120 patient appointments a week.",
            "operations": "Booking and confirming appointments, insurance claim data entry, answering patient questions about hours, prices and aftercare, and requesting reviews after treatment.",
            "pain_points": "No-shows leave expensive gaps. Front desk spends hours on the phone confirming appointments and answering the same questions. Insurance details get retyped from forms into Dentrix. Nobody asks happy patients for reviews.",
            "software": "Dentrix, Google Calendar, Gmail, Google Business Profile",
            "tasks": [
                {"name": "Schedule appointments and send reminders", "minutes": 8, "per_week": 150},
                {"name": "Insurance claim data entry", "minutes": 12, "per_week": 90},
                {"name": "Answer patient questions by phone and email", "minutes": 6, "per_week": 110},
                {"name": "Ask patients for reviews", "minutes": 5, "per_week": 25},
            ],
        },
    },
    {
        "id": "trailhead-supply",
        "label": "Trailhead Supply Co. (e-commerce, 6 people)",
        "intake": {
            "business_name": "Trailhead Supply Co.",
            "industry": "ecommerce",
            "employees": 6,
            "hourly_rate": 26,
            "description": "An online store selling camping and hiking gear, about 900 orders a month through Shopify. Small team: owner, two warehouse staff, two support staff, one bookkeeper.",
            "operations": "Picking and shipping orders, answering order status questions, checking inventory, processing supplier invoices and weekly sales reporting.",
            "pain_points": "Half of all support messages are customers asking where their order is. Stock runs out on popular items because nobody checks levels until it is too late. Supplier invoices are typed into QuickBooks by hand. The weekly sales report is built in a spreadsheet every Monday.",
            "software": "Shopify, QuickBooks, Gmail, Google Sheets",
            "tasks": [
                {"name": "Answer order status customer questions", "minutes": 5, "per_week": 200},
                {"name": "Check inventory and stock levels", "minutes": 20, "per_week": 35},
                {"name": "Process supplier invoices", "minutes": 15, "per_week": 40},
                {"name": "Build the weekly sales report", "minutes": 60, "per_week": 3},
            ],
        },
    },
]


def get_sample(sample_id):
    for sample in SAMPLES:
        if sample["id"] == sample_id:
            return sample
    return None
