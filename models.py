from dataclasses import dataclass, asdict
from datetime import date
from typing import List, Dict, Any
import json

@dataclass
class JobDetail:
    """Represents a single job detail item"""
    description: str
    qty: int
    rate: float
    payment: float

@dataclass
class JobCard:
    """Represents a complete job card"""
    wo_number: str
    date: date
    customer_name: str
    contact_person: str
    contact_no: str
    job_name: str
    final_qty: int
    gsm: str
    paper_type: str
    paper_size: str
    final_cut_size: str
    paper_required: int
    westage: str
    no_of_colours: int
    impression: str
    sample_given: str
    date_of_delivery: date
    punch: bool
    punching: bool
    positive_tracing: bool
    plate: str
    lamination: bool
    binding: str
    gripper_palti: bool
    side_palti: bool
    single_side: bool
    front_back: bool
    remarks: str
    job_details: List[Dict[str, Any]]
    
    def to_dict(self):
        """Convert JobCard to dictionary for database storage"""
        data = asdict(self)
        # Convert dates to strings
        data['date'] = self.date.isoformat()
        data['date_of_delivery'] = self.date_of_delivery.isoformat()
        # Convert job_details to JSON string
        data['job_details'] = json.dumps(self.job_details)
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """Create JobCard from dictionary (from database)"""
        # Convert date strings back to date objects
        if isinstance(data['date'], str):
            data['date'] = date.fromisoformat(data['date'])
        if isinstance(data['date_of_delivery'], str):
            data['date_of_delivery'] = date.fromisoformat(data['date_of_delivery'])
        
        # Convert job_details from JSON string
        if isinstance(data['job_details'], str):
            data['job_details'] = json.loads(data['job_details'])
        
        return cls(**data)
    
    def get_total_payment(self) -> float:
        """Calculate total payment from all job details"""
        return sum(detail['payment'] for detail in self.job_details)
    
    def get_processing_options(self) -> List[str]:
        """Get list of selected processing options"""
        options = []
        if self.punch:
            options.append("Punch")
        if self.punching:
            options.append("Punching")
        if self.positive_tracing:
            options.append("Positive/Tracing")
        if self.lamination:
            options.append("Lamination")
        if self.plate:
            options.append(f"Plate: {self.plate}")
        if self.binding:
            options.append(f"Binding: {self.binding}")
        return options
    
    def get_imposition_options(self) -> List[str]:
        """Get list of selected imposition options"""
        options = []
        if self.gripper_palti:
            options.append("Gripper Palti")
        if self.side_palti:
            options.append("Side Palti")
        if self.single_side:
            options.append("Single Side")
        if self.front_back:
            options.append("Front Back")
        return options
