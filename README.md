# 🏢 SEEB Developers Platform

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57)
![Status](https://img.shields.io/badge/Status-Active-success)

A full-stack real estate management and lead-generation portal designed to bridge the gap between prospective property buyers and developers. 

This monolithic application features a dynamic public-facing property showcase and a secure, role-based administrative dashboard for managing real estate assets, tracking construction milestones, and capturing inbound sales inquiries.

## 📸 System Previews

| Public Client Portal | Secure Admin Dashboard |
| :---: | :---: |

<img width="1911" height="897" alt="Screenshot 2026-07-25 112006" src="https://github.com/user-attachments/assets/8119eb58-4e73-4eb2-ad99-6ecf89927ee8" />
<img width="1917" height="907" alt="Screenshot 2026-07-25 111626" src="https://github.com/user-attachments/assets/64af1285-e8ef-40e1-b5ca-b2cdc851a469" />
<img width="1902" height="887" alt="Screenshot 2026-07-25 111934" src="https://github.com/user-attachments/assets/f42a1ab0-8a54-49d3-91d6-4f9875be117e" />



## 🚀 Technical Architecture

This platform leverages a modern, lightweight backend stack optimized for high I/O performance and rapid data serving:

* **Backend Framework:** FastAPI
* **Database:** SQLite configured with SQLAlchemy ORM (Database-agnostic design, ready for PostgreSQL/MySQL migration)
* **Frontend Engine:** Jinja2 Templating with responsive HTML/CSS
* **Data Serialization:** Pydantic (via FastAPI dependencies)

## ✨ Core Business Features

* **Dynamic Asset Routing:** RESTful architecture automatically generates property detail pages by querying relational DB IDs, eliminating hardcoded frontend pages.
* **Role-Based Access Control (RBAC):** Secure session-based authentication protecting the administrative control room.
* **Automated File Management:** Integrated CRUD system for property gallery uploads that dynamically purges orphaned images from the local disk to prevent storage bloat.
* **Business Intelligence Export:** In-memory generation of CSV reports (using `io.StringIO`) for sales leads and project portfolio metrics, allowing zero-footprint data downloads.

## 🗄️ Database Schema

The relational database is structured to handle multiple properties, granular gallery assets, and user inquiries:
* `projects`: Core table for real estate developments.
* `project_images`: One-to-many relationship linking multiple gallery assets to a single project.
* `units`: Available residential/commercial units tied to specific developments.
* `leads`: Captures inbound customer data and specific property interest.

## 🛠️ Installation & Local Development

To run this application locally, ensure you have Python installed and follow these steps:

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/IrfanKhan/seeb-real-estate-platform.git](https://github.com/IrfanKhan/seeb-real-estate-platform.git)
   cd seeb-real-estate-platform
Initialize a virtual environment:

Bash
python -m venv venv
source venv/bin/activate  # On Windows use: .\venv\Scripts\activate
Install project dependencies:

Bash
pip install -r requirements.txt
Configure Environment Variables:
Create a .env file in the root directory to establish admin credentials:

Code snippet
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your_secure_password
Start the ASGI server:

Bash
uvicorn main:app --reload --port 8080
Navigate to http://127.0.0.1:8080 to interact with the public platform, or /login to access the admin portal.

Designed and developed by Irfan Khan.<img width="1911" height="897" alt="Screenshot 2026-07-25 112006" src="https://github.com/user-attachments/assets/1ef57af2-3739-499c-9716-74e1eeb77ade" />

