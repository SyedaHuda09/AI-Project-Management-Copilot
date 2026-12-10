from datetime import date, timedelta
from sqlalchemy.orm import Session
from app.models import Project, Issue

def seed_demo(db: Session):
    if db.query(Project).count(): return
    p = Project(name="Customer Insights Platform", owner="Product & Engineering", status="active", target_date=date.today()+timedelta(days=24), description="Unified customer analytics platform for internal product teams.")
    q = Project(name="AI Support Assistant", owner="Applied AI Team", status="active", target_date=date.today()+timedelta(days=42), description="Retrieval-augmented support assistant with human escalation.")
    db.add_all([p,q]); db.flush()
    rows=[(p.id,"CIP-11","Implement event ingestion pipeline","In Progress","High",-2,False),(p.id,"CIP-12","Define analytics data contracts","Done","Medium",-8,False),(p.id,"CIP-13","Add role-based dashboard access","Blocked","High",3,True),(p.id,"CIP-14","Prepare UAT test scenarios","To Do","Medium",7,False),(q.id,"ASA-21","Evaluate embedding models","Done","Medium",-4,False),(q.id,"ASA-22","Implement document retrieval API","In Progress","High",2,False),(q.id,"ASA-23","Create escalation workflow","To Do","Medium",12,False),(q.id,"ASA-24","Security review of prompt handling","Blocked","Highest",1,True)]
    for pid,key,summary,status,priority,days,blocked in rows:
        db.add(Issue(project_id=pid,key=key,summary=summary,status=status,priority=priority,assignee="Project Team",due_date=date.today()+timedelta(days=days),blocked=blocked))
    db.commit()
