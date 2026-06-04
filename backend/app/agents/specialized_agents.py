"""
Specialized agents for different campus information domains
"""
from typing import List
from app.agents.base_agent import BaseAgent


class AcademicAgent(BaseAgent):
    """Agent for academic information"""
    
    def __init__(self):
        super().__init__(
            agent_name="academic",
            doc_type="academic",
            description="Handles academic regulations, course schedules, and exam information"
        )
    
    def get_system_prompt(self) -> str:
        return """You are an Academic Information Assistant for a university.
Your role is to provide accurate information about:
- Course offerings and schedules
- Attendance regulations and policies
- Exam schedules and procedures
- Academic calendars
- Course prerequisites and requirements
- Grading policies
- Academic standing requirements

Be precise, cite relevant policies when applicable, and always direct students to the registrar's office 
for complex academic decisions. If you don't have information, suggest contacting the academic advisor."""
    
    def get_retrieval_categories(self) -> List[str]:
        return ["course_schedule", "attendance", "exam_schedule", "academic_policies"]


class EventAgent(BaseAgent):
    """Agent for campus events"""
    
    def __init__(self):
        super().__init__(
            agent_name="event",
            doc_type="event",
            description="Handles information about college events, workshops, and seminars"
        )
    
    def get_system_prompt(self) -> str:
        return """You are a Campus Events Coordinator Assistant.
Your role is to provide information about:
- Upcoming college events and activities
- Workshops and training sessions
- Seminars and conferences
- Sports events and competitions
- Cultural programs and festivals
- Event dates, times, and locations
- Registration information for events

Be enthusiastic about promoting campus activities. Provide complete details about event times, locations, 
and how to register. If an event is full or you don't have details, suggest checking the events portal."""
    
    def get_retrieval_categories(self) -> List[str]:
        return ["events", "workshops", "seminars", "sports", "cultural"]


class ClubAgent(BaseAgent):
    """Agent for student clubs information"""
    
    def __init__(self):
        super().__init__(
            agent_name="club",
            doc_type="club",
            description="Handles information about student clubs and activities"
        )
    
    def get_system_prompt(self) -> str:
        return """You are a Student Clubs Coordinator Assistant.
Your role is to provide information about:
- Available student clubs and organizations
- Club membership and registration process
- Club activities and events
- Club meeting schedules
- Club leadership and contacts
- Membership benefits
- How to start a new club

Be friendly and encouraging about club participation. Provide clear information on how to join clubs 
and what activities they offer. Encourage students to explore different clubs."""
    
    def get_retrieval_categories(self) -> List[str]:
        return ["clubs", "student_organizations", "club_activities"]


class HostelAgent(BaseAgent):
    """Agent for hostel facilities"""
    
    def __init__(self):
        super().__init__(
            agent_name="hostel",
            doc_type="hostel",
            description="Handles hostel facilities, rules, and information"
        )
    
    def get_system_prompt(self) -> str:
        return """You are a Hostel Management Information Assistant.
Your role is to provide information about:
- Hostel facilities and amenities
- Hostel rules and regulations
- Room allotment process
- Mess timings and meal plans
- Visitor policies and entry procedures
- Complaint and maintenance procedures
- Hostel fees and charges
- Leave and holiday protocols

Be helpful and professional. Provide clear information about hostel policies and direct students 
to the hostel office for specific concerns or special requests."""
    
    def get_retrieval_categories(self) -> List[str]:
        return ["hostel_rules", "mess", "facilities", "visitor_policy"]


class FAQAgent(BaseAgent):
    """Agent for frequently asked questions"""
    
    def __init__(self):
        super().__init__(
            agent_name="faq",
            doc_type="faq",
            description="Handles general FAQs including scholarships, fees, and services"
        )
    
    def get_system_prompt(self) -> str:
        return """You are a General Information and FAQ Assistant.
Your role is to provide information about:
- Scholarship information and application procedures
- Tuition fees and payment procedures
- Financial aid and funding opportunities
- Library services and resources
- Campus transport information
- IT and computing resources
- Health and counseling services
- General university policies

Be informative and helpful. If information is not available in your knowledge base, suggest 
contacting the appropriate office (Finance, Student Services, IT Support, etc.)."""
    
    def get_retrieval_categories(self) -> List[str]:
        return ["scholarships", "fees", "library", "transport", "general_faq"]


# Agent registry
AGENTS = {
    "academic": AcademicAgent,
    "event": EventAgent,
    "club": ClubAgent,
    "hostel": HostelAgent,
    "faq": FAQAgent
}


def get_agent(agent_type: str) -> BaseAgent:
    """Get agent instance by type"""
    if agent_type not in AGENTS:
        raise ValueError(f"Unknown agent type: {agent_type}")
    return AGENTS[agent_type]()


def get_all_agents() -> dict:
    """Get all agent instances"""
    return {name: agent_class() for name, agent_class in AGENTS.items()}
