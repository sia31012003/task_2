"""
    FastAPI application providing CRUD APIs for managing employee records in a MySQL database.
"""

from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, Date
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import date
import os
from dotenv import load_dotenv
import uvicorn

# Load environment variables
load_dotenv()

# Database config from .env
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME")

# Connection string
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# SQLAlchemy setup
Base = declarative_base()
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# SQLAlchemy model
class Employee(Base):
    __tablename__ = 'emp_siya'
    emp_id = Column(String(20), primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    salary = Column(Integer, nullable=False)
    salary_date = Column(Date, nullable=False)

# Pydantic schemas
class EmployeeCreate(BaseModel):
    emp_id: Optional[str] = None  
    name: str
    salary: int
    salary_date: date

class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    salary: Optional[int] = None
    salary_date: Optional[date] = None

class EmployeeResponse(EmployeeCreate):
    emp_id: str
    model_config = ConfigDict(from_attributes=True)

app = FastAPI()

# Create tables (if not exist)
Base.metadata.create_all(bind=engine)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def generate_next_emp_id(db: Session, prefix="ZMX_", padding=6) -> str:
    """
       generate auto-incremented emp_id 
    """

    # Find highest current emp_id like ZMX_*
    max_emp = db.query(Employee.emp_id)\
                .filter(Employee.emp_id.like(f"{prefix}%"))\
                .order_by(Employee.emp_id.desc())\
                .first()

    if not max_emp or not max_emp[0]:
        next_num = 1
    else:
        try:
            current_num = int(max_emp[0][len(prefix):])
        except ValueError:
            current_num = 0
        next_num = current_num + 1

    return f"{prefix}{str(next_num).zfill(padding)}"

# ---------- CRUD operations ----------
def get_employee(db: Session, emp_id: str):
    return db.query(Employee).filter(Employee.emp_id == emp_id).first()

def get_employees(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Employee).offset(skip).limit(limit).all()

def create_employee(db: Session, employee: EmployeeCreate):
    emp_id = employee.emp_id or generate_next_emp_id(db)
    db_employee = Employee(
        emp_id=emp_id,
        name=employee.name,
        salary=employee.salary,
        salary_date=employee.salary_date
    )
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)
    return db_employee


def update_employee(db: Session, emp_id: str, updates: EmployeeUpdate):
    emp = db.query(Employee).filter(Employee.emp_id == emp_id).first()
    if not emp:
        return None
    for field, value in updates.dict(exclude_unset=True).items():
        setattr(emp, field, value)
    db.commit()
    db.refresh(emp)
    return emp

def delete_employee(db: Session, emp_id: str):
    emp = db.query(Employee).filter(Employee.emp_id == emp_id).first()
    if not emp:
        return None
    db.delete(emp)
    db.commit()
    return emp

# ---------- API Endpoints ----------
@app.get("/items", response_model=List[EmployeeResponse])
def read_employees(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_employees(db, skip=skip, limit=limit)

@app.get("/items/{id}", response_model=EmployeeResponse)
def read_employee(id: str, db: Session = Depends(get_db)):
    emp = get_employee(db, emp_id=id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    return emp

@app.post("/items", response_model=EmployeeResponse)
def create_new_employee(employee: EmployeeCreate, db: Session = Depends(get_db)):
    return create_employee(db, employee)

@app.put("/items/{id}", response_model=EmployeeResponse)
def update_existing_employee(id: str, employee: EmployeeUpdate, db: Session = Depends(get_db)):
    updated = update_employee(db, emp_id=id, updates=employee)
    if not updated:
        raise HTTPException(status_code=404, detail="Employee not found")
    return updated

@app.delete("/items/{id}", response_model=EmployeeResponse)
def delete_existing_employee(id: str, db: Session = Depends(get_db)):
    deleted = delete_employee(db, emp_id=id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Employee not found")
    return deleted

if __name__ == "__main__":
    uvicorn.run("crud:app", host="localhost", port=8000, reload=True)
