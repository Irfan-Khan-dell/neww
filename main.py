from fastapi import FastAPI, Request, Form, Depends, UploadFile, File, HTTPException, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List
import shutil
import os
import csv
import io
from dotenv import load_dotenv
import models
from database import engine, SessionLocal

load_dotenv()

# Initialize tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Seeb Developers Platform")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Database session dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "default_fallback_password")

def verify_admin(request: Request):
    session_cookie = request.cookies.get("admin_session")
    if session_cookie != "authenticated":
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER,
            headers={"Location": "/login"}
        )

def save_uploaded_image(image: UploadFile):
    if image and image.filename:
        os.makedirs("static/images", exist_ok=True)
        safe_filename = image.filename.replace(" ", "_")
        file_location = f"static/images/{safe_filename}"
        with open(file_location, "wb+") as file_object:
            shutil.copyfileobj(image.file, file_object)
        return f"/{file_location}"
    return None

# --- PUBLIC ROUTING SYSTEM ---
@app.get("/", response_class=HTMLResponse)
async def home_page(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.get("/projects", response_class=HTMLResponse)
async def projects_page(request: Request, db: Session = Depends(get_db)):
    db_projects = db.query(models.Project).all()
    return templates.TemplateResponse(request=request, name="projects.html", context={"projects": db_projects})

# --- NEW: SINGLE PROJECT DETAIL VIEW ---
@app.get("/projects/{project_id}", response_class=HTMLResponse)
async def project_detail_page(project_id: int, request: Request, db: Session = Depends(get_db)):
    # Look up the specific building by its ID
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    
    # If someone manually types an ID that doesn't exist, show a 404
    if not project:
        raise HTTPException(status_code=404, detail="Development not found")
        
    # Render the new full-detail view template
    return templates.TemplateResponse(
        request=request, 
        name="project_detail.html", 
        context={"project": project}
    )

@app.get("/about", response_class=HTMLResponse)
async def legacy_page(request: Request):
    return templates.TemplateResponse(request=request, name="about.html")

@app.get("/contact", response_class=HTMLResponse)
async def contact_page(request: Request):
    return templates.TemplateResponse(request=request, name="contact.html")

@app.post("/submit-lead", response_class=HTMLResponse)
async def handle_lead_submission(
    request: Request,
    name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(...),
    project_interest: str = Form(...),
    db: Session = Depends(get_db)
):
    new_lead = models.Lead(name=name, phone=phone, email=email, project_interest=project_interest)
    db.add(new_lead)
    db.commit()
    return templates.TemplateResponse(
        request=request, 
        name="contact.html", 
        context={"success_message": "Thank you! Our Seeb sales team will contact you shortly."}
    )

# --- PORTAL SECURITY AUDIT & AUTH ---
@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.post("/login")
async def process_login(request: Request, username: str = Form(...), password: str = Form(...)):
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        redirect = RedirectResponse(url="/admin", status_code=303)
        redirect.set_cookie(key="admin_session", value="authenticated", httponly=True)
        return redirect
    return templates.TemplateResponse(
        request=request, 
        name="login.html", 
        context={"error_message": "Access Denied. Invalid credential layout."}
    )

@app.get("/logout")
async def logout():
    redirect = RedirectResponse(url="/login", status_code=303)
    redirect.delete_cookie("admin_session")
    return redirect

# --- CONTROL ROOM PANEL ARCHITECTURE ---
@app.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request, db: Session = Depends(get_db), _ = Depends(verify_admin)):
    db_projects = db.query(models.Project).all()
    db_leads = db.query(models.Lead).order_by(models.Lead.created_at.desc()).all()
    return templates.TemplateResponse(request=request, name="admin.html", context={"projects": db_projects, "leads": db_leads})

@app.post("/admin/add-project")
async def add_new_project(
    name: str = Form(...),
    project_type: str = Form(...),
    progress_percentage: int = Form(...),
    completion_target: str = Form(...),
    image: UploadFile = File(None),
    gallery_images: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    _ = Depends(verify_admin)
):
    main_img = save_uploaded_image(image) or "/static/images/placeholder.jpg"
    new_project = models.Project(
        name=name, project_type=project_type, progress_percentage=progress_percentage,
        completion_target=completion_target, image_url=main_img
    )
    db.add(new_project)
    db.commit()
    db.refresh(new_project)

    saved_count = 0
    for g_img in gallery_images:
        if saved_count >= 20: 
            break
        g_url = save_uploaded_image(g_img)
        if g_url:
            db.add(models.ProjectImage(url=g_url, project_id=new_project.id))
            saved_count += 1
            
    db.commit()
    return RedirectResponse(url="/admin", status_code=303)

@app.get("/admin/edit-project/{project_id}", response_class=HTMLResponse)
async def edit_project_page(project_id: int, request: Request, db: Session = Depends(get_db), _ = Depends(verify_admin)):
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project: 
        raise HTTPException(status_code=404, detail="Target tracking mapping failed.")
    return templates.TemplateResponse(request=request, name="edit.html", context={"project": project})

@app.post("/admin/edit-project/{project_id}")
async def save_project_edit(
    project_id: int,
    name: str = Form(...),
    project_type: str = Form(...),
    progress_percentage: int = Form(...),
    completion_target: str = Form(...),
    image: UploadFile = File(None),
    gallery_images: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    _ = Depends(verify_admin)
):
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    
    project.name = name
    project.project_type = project_type
    project.progress_percentage = progress_percentage
    project.completion_target = completion_target
    
    new_main = save_uploaded_image(image)
    if new_main: 
        project.image_url = new_main
        
    if gallery_images and gallery_images[0].filename:
        for old_pic in project.gallery:
            file_path = old_pic.url.lstrip("/")
            if os.path.exists(file_path): 
                os.remove(file_path)
            db.delete(old_pic)
            
        saved_count = 0
        for g_img in gallery_images:
            if saved_count >= 20: 
                break
            g_url = save_uploaded_image(g_img)
            if g_url:
                db.add(models.ProjectImage(url=g_url, project_id=project.id))
                saved_count += 1

    db.commit()
    return RedirectResponse(url="/admin", status_code=303)

@app.post("/admin/delete-project/{project_id}")
async def delete_project(project_id: int, db: Session = Depends(get_db), _ = Depends(verify_admin)):
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project: 
        raise HTTPException(status_code=404, detail="Purge target offline.")
    
    all_files = [project.image_url] + [img.url for img in project.gallery]
    for url_path in all_files:
        if url_path and url_path != "/static/images/placeholder.jpg":
            disk_path = url_path.lstrip("/")
            if os.path.exists(disk_path): 
                os.remove(disk_path)
                
    db.delete(project)
    db.commit()
    return RedirectResponse(url="/admin", status_code=303)

# --- BUSINESS INTELLIGENCE EXTRACTION DATA ROUTES ---
@app.get("/admin/export/projects")
async def export_projects_to_excel(db: Session = Depends(get_db), _ = Depends(verify_admin)):
    projects = db.query(models.Project).all()
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["System ID", "Project Variant", "Category Blueprint", "Completion Tracker (%)", "Timeline Metric"])
    
    for item in projects:
        writer.writerow([item.id, item.name, item.project_type, item.progress_percentage, item.completion_target])
        
    response = Response(content=stream.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=Seeb_Corporate_Portfolio_Metrics.csv"
    return response

@app.get("/admin/export/leads")
async def export_leads_to_excel(db: Session = Depends(get_db), _ = Depends(verify_admin)):
    leads = db.query(models.Lead).order_by(models.Lead.created_at.desc()).all()
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["Lead Record ID", "Timestamp Capture", "Client Name Profile", "Phone Routing ID", "Electronic Mail", "Target Portfolio Element"])
    
    for contact in leads:
        writer.writerow([contact.id, contact.created_at.strftime('%Y-%m-%d %H:%M'), contact.name, contact.phone, contact.email, contact.project_interest])
        
    response = Response(content=stream.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=Seeb_Sales_Leads_Report.csv"
    return response