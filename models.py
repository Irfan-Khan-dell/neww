from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base
import datetime

class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)          
    project_type = Column(String)              
    progress_percentage = Column(Integer, default=0) 
    completion_target = Column(String)         
    image_url = Column(String, default="/static/images/placeholder.jpg") 
    
    units = relationship("Unit", back_populates="project")
    gallery = relationship("ProjectImage", back_populates="project", cascade="all, delete-orphan")

class ProjectImage(Base):
    __tablename__ = "project_images"
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String)
    project_id = Column(Integer, ForeignKey("projects.id"))
    project = relationship("Project", back_populates="gallery")

class Unit(Base):
    __tablename__ = "units"
    id = Column(Integer, primary_key=True, index=True)
    unit_type = Column(String)                 
    area_sqm = Column(Float)                   
    price_omr = Column(Float)                  
    status = Column(String, default="Available") 
    project_id = Column(Integer, ForeignKey("projects.id"))
    project = relationship("Project", back_populates="units")

class Lead(Base):
    __tablename__ = "leads"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    phone = Column(String)
    email = Column(String)
    project_interest = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)