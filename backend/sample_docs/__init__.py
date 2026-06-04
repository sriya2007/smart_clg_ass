"""
Sample campus documents for testing RAG
"""

# Create sample_docs with test PDFs content in text format

ACADEMIC_REGULATIONS = """
ACADEMIC REGULATIONS AND POLICIES

1. COURSE REGISTRATION
- Students must register for courses within the registration period
- Minimum course load: 12 credits per semester
- Maximum course load: 18 credits per semester
- Late registration: +$50 fee per course

2. ATTENDANCE POLICY
- Minimum attendance requirement: 75%
- Teachers maintain attendance records
- More than 3 consecutive absences may result in course drop
- Medical/emergency absences require documentation

3. GRADING SYSTEM
- A: 90-100% (4.0 GPA)
- B: 80-89% (3.0 GPA)
- C: 70-79% (2.0 GPA)
- D: 60-69% (1.0 GPA)
- F: Below 60% (0.0 GPA)

4. EXAMINATION SCHEDULE
- Mid-term exams: Week 7-8
- End-term exams: Week 15-16
- No examination on Sundays or public holidays
- Exam duration: 2-3 hours per exam

5. ACADEMIC STANDING
- Minimum GPA requirement: 2.0
- Probation if GPA falls below 2.0
- Dismissal if GPA remains below 1.5 for two consecutive semesters
"""

EVENT_CALENDAR = """
COLLEGE EVENTS AND ACTIVITIES CALENDAR 2024

JANUARY:
- Jan 15: Orientation Week (New Students)
- Jan 20-22: Sports Fest (On-campus)
- Jan 28: Cultural Night

FEBRUARY:
- Feb 10: Independence Day Celebration
- Feb 14: Tech Symposium
- Feb 25: Career Fair

MARCH:
- Mar 5-7: Inter-college Competition
- Mar 15: Women's Day Special Event
- Mar 20: Music Festival

APRIL:
- Apr 8: Graduation Ceremony
- Apr 22: Summer Internship Orientation

MAY:
- May 1: Labour Day Holiday
- May 15-17: End-term Exams

REGISTRATION:
- Online registration for all events on Student Portal
- Event fees: $5-15 (varies by event)
- Deadline: 1 day before event
"""

CLUB_DIRECTORY = """
STUDENT CLUBS AND ORGANIZATIONS

1. CODING CLUB
   - President: John Smith
   - Members: 150+
   - Meetings: Every Tuesday, 5 PM, Room 301
   - Activities: Hackathons, Coding Competitions, Workshops
   - Membership: Free
   - Contact: coding.club@campus.edu

2. CULTURAL CLUB
   - President: Maria Garcia
   - Members: 80+
   - Meetings: Every Wednesday, 6 PM, Auditorium
   - Activities: Dance, Music, Drama, Cultural Exchange
   - Membership: $10/semester
   - Contact: culture@campus.edu

3. DEBATE CLUB
   - President: Alex Johnson
   - Members: 60+
   - Meetings: Every Thursday, 4 PM, Room 205
   - Activities: Debates, Discussions, Public Speaking
   - Membership: Free
   - Contact: debate@campus.edu

4. ENTREPRENEURSHIP CLUB
   - President: Sarah Lee
   - Members: 100+
   - Meetings: Bi-weekly, Fridays 5 PM
   - Activities: Startup Ideas, Business Pitch Events
   - Membership: Free
   - Contact: startup@campus.edu

5. ENVIRONMENTAL CLUB
   - President: Mike Wilson
   - Members: 70+
   - Meetings: Every Monday, 4 PM
   - Activities: Campus Cleanup, Green Initiatives
   - Membership: Free
   - Contact: green@campus.edu

HOW TO JOIN:
1. Attend club meeting
2. Fill membership form
3. Pay any applicable fee
4. Get ID card from club president
"""

HOSTEL_HANDBOOK = """
HOSTEL FACILITIES AND RULES HANDBOOK

1. HOSTEL ACCOMMODATION
   - Single rooms: $3000/semester
   - Double rooms: $2000/semester per person
   - Triple rooms: $1500/semester per person
   - Facilities: WiFi, Laundry, Gym, Cafeteria

2. CHECK-IN/CHECK-OUT
   - Check-in: First week of semester
   - Check-out: Exam completion
   - Baggage storage: Available during vacation
   - Lost keys fine: $25

3. ROOM RULES
   - Quiet hours: 10 PM - 8 AM
   - No cooking in rooms
   - No smoking or alcohol
   - Room inspection: Every Sunday
   - Cleanliness standard: Room must be clean at all times

4. MESS FACILITIES
   - Breakfast: 7:00 AM - 9:00 AM
   - Lunch: 12:30 PM - 2:00 PM
   - Dinner: 7:00 PM - 9:00 PM
   - Meal plan: Mandatory (included in hostel fee)
   - Special diets: Notify administration

5. VISITOR POLICY
   - Visiting hours: 3 PM - 7 PM daily
   - Advance notice required for overnight stays
   - Visitors must check in at reception
   - Restricted areas: Bedrooms after 8 PM

6. COMPLAINT PROCEDURE
   - Submit complaint to Hostel Office (Room 101)
   - Response time: Within 48 hours
   - Serious issues: Direct to Hostel Warden
   - Emergency: Contact Security (Ext. 5555)

7. FEES AND CHARGES
   - Hostel Fee: Included in tuition
   - Late checkout: $10/hour
   - Maintenance damage: Actual cost
   - Utility charges: Included
"""

FAQ_CONTENT = """
FREQUENTLY ASKED QUESTIONS

SCHOLARSHIPS:
Q: How can I apply for a scholarship?
A: Visit the Financial Aid Office or go to student portal > Scholarships > Apply

Q: What is the merit scholarship amount?
A: Merit scholarships range from $5000-$15000/year based on GPA

Q: Are there need-based scholarships?
A: Yes, submit FAFSA form to apply for need-based aid

FEES:
Q: When is tuition due?
A: Due by first day of semester or registration will be cancelled

Q: What is the payment plan option?
A: Monthly installments available with no interest

Q: Is there a refund policy?
A: 100% refund if dropped within 1st week, sliding scale after that

LIBRARY:
Q: What are library hours?
A: Monday-Friday: 8 AM - 10 PM, Saturday-Sunday: 10 AM - 6 PM

Q: How many books can I borrow?
A: Up to 5 books per semester, 21-day checkout period

Q: Is there a fine for overdue books?
A: $0.25 per day per book

TRANSPORT:
Q: Is campus transport free?
A: Yes, shuttle service is free for all students

Q: What are shuttle timings?
A: Every 30 minutes from 7 AM - 7 PM, main routes only

Q: How do I book the shuttle?
A: Download Campus Shuttle App or call Ext. 2222

IT RESOURCES:
Q: How do I get IT support?
A: Email it.support@campus.edu or visit IT Help Desk (Room 102)

Q: Are laptops available for borrowing?
A: Yes, 3-hour reservation available with student ID
"""

# Save these to files
if __name__ == "__main__":
    import os
    
    docs_dir = "sample_docs"
    os.makedirs(docs_dir, exist_ok=True)
    
    with open(os.path.join(docs_dir, "academic_regulations.txt"), "w") as f:
        f.write(ACADEMIC_REGULATIONS)
    
    with open(os.path.join(docs_dir, "event_calendar.txt"), "w") as f:
        f.write(EVENT_CALENDAR)
    
    with open(os.path.join(docs_dir, "club_directory.txt"), "w") as f:
        f.write(CLUB_DIRECTORY)
    
    with open(os.path.join(docs_dir, "hostel_handbook.txt"), "w") as f:
        f.write(HOSTEL_HANDBOOK)
    
    with open(os.path.join(docs_dir, "faq.txt"), "w") as f:
        f.write(FAQ_CONTENT)
    
    print("Sample documents created successfully!")
