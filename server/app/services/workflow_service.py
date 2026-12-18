from typing import Dict, List, Optional

# Centralized Department and Category Mapping for CivicFix
CATEGORY_DEPT_MAP: Dict[str, str] = {
    "Road Maintenance": "Roads & Infrastructure Department",
    "Water Supply": "Water Supply & Sewage Board",
    "Sanitation": "Sanitation & Waste Management",
    "Electricity": "Electrical & Streetlighting Department",
    "Drainage": "Water Supply & Sewage Board",
    "Public Safety": "Public Safety & Municipal Enforcement",
    "Other": "General Municipal Services",
    "Roads & Potholes": "Roads & Infrastructure Department",
    "Garbage & Sanitation": "Sanitation & Waste Management",
    "Water & Drainage": "Water Supply & Sewage Board",
    "Electricity & Streetlights": "Electrical & Streetlighting Department",
    "Public Infrastructure": "Roads & Infrastructure Department"
}

def get_department_for_category(category: Optional[str]) -> str:
    if not category:
        return "General Municipal Services"
    return CATEGORY_DEPT_MAP.get(category.strip(), "General Municipal Services")

def get_allowed_transitions(current_status: str, role: str) -> List[str]:
    # Consistent workflow: Submitted -> Assigned -> In Progress -> Resolved -> Closed (plus Rejected)
    transitions = {
        "Submitted": ["Assigned", "In Progress", "Rejected"],
        "Assigned": ["In Progress", "Rejected"],
        "In Progress": ["Resolved", "Rejected"],
        "Resolved": ["Closed"],
        "Closed": [],
        "Rejected": []
    }
    return transitions.get(current_status, [])
