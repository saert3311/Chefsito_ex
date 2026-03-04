# Chefsito Menus API

A Django-based REST API for managing restaurant menus, categories, items, dynamic modifiers, and dietary tags. This backend provides secure, tenant-isolated administration for restaurant owners, as well as read-only endpoints for the public menu interface, complete with dynamic QR Code generation.

## Features

- **Multi-Tenancy:** A single Owner can create and manage multiple Restaurants under one account.
- **Dynamic Hierarchy:** Manage deeply nested data: `Restaurants` -> `Menus` -> `Categories` -> `Items` -> `Modifiers` & `Tags`.
- **Dynamic QR Codes:** Automatically generates and stores a scannable QR Code image whenever a new Menu is created.
- **Strict Permissions:** Built with custom DRF permissions (`IsOwner`) to guarantee data security between different restaurant administrative accounts.
- **Optimized Public Output:** Open read-only APIs explicitly designed to return the full nested menu hierarchy in a single, fast request for customer-facing web/mobile clients.
- **Auto-generated API Docs:** Integrated with `drf-spectacular` for OpenAPI 3.0 compliant interactive documentation (Swagger & ReDoc).

---

## 🚀 Quick Start / Local Setup

### 1. Prerequisites
- Python 3.10+
- `pip`

### 2. Installation
Clone the repository and jump into the project folder, then set up your environment:

```bash
# Create and activate a Virtual Environment
python -m venv .venv

# On Windows:
.venv\Scripts\activate
# On Linux/Mac:
source .venv/bin/activate

# Install the required dependencies
pip install -r requirements.txt
```

### 3. Database & Migrations
We use SQLite for local development. Run standard Django migrations to set up the schema:
```bash
python manage.py migrate
```

### 4. Running the Server
```bash
python manage.py runserver
```
The application will be available at `http://127.0.0.1:8000/`.

### 5. Running Tests
The project contains an extensive test suite across 14 modules validating ownership and public endpoints:
```bash
python manage.py test menus
```

---

## 📚 API Documentation

Once the server is running, you can access the interactive API documentation pages generated via Swagger/ReDoc:
- **Swagger UI**: [http://127.0.0.1:8000/api/schema/swagger-ui/](http://127.0.0.1:8000/api/schema/swagger-ui/)
- **ReDoc UI**: [http://127.0.0.1:8000/api/schema/redoc/](http://127.0.0.1:8000/api/schema/redoc/)
- **Raw OpenAPI Schema**: `http://127.0.0.1:8000/api/schema/`

### Core Endpoints Overview

#### 🔒 Owner Endpoints (Authentication Required)
Owners can perform full CRUD (Create, Read, Update, Delete) operations. These API endpoints check the authenticated user and *only* retrieve or modify objects that directly belong to them.

- `/api/owner/restaurants/` : Manage restaurants. Creates a clean `slug` automatically based on the username.
- `/api/owner/menus/` : Manage entire menus. Automatically generates a QR Code upon creation linking to the public URL.
- `/api/owner/categories/` : Manage sections within a menu (e.g., "Starters", "Mains"). Includes an `order` field.
- `/api/owner/items/` : Manage physical dishes and prices.
- `/api/owner/modifiers/` : Manage extra options for a dish (e.g., "Extra Cheese" +$1.50).

#### 📖 Public Endpoints (Read-Only)
These endpoints do not require authentication and are optimized to provide read-heavy data to public-facing frontend applications (like the actual digital menu loaded by the QR code).

- `GET /api/public/restaurants/` : Browse public restaurants.
- `GET /api/public/restaurants/<slug>/` : Fetch a specific restaurant by its unique URL slug.
- `GET /api/public/menus/?restaurant=<slug>` : Fetch a specific menu. This view generates a deeply nested JSON payload containing all Categories, Items, Dietary Tags, and Modifiers required to build a full frontend view in just one HTTP request.

#### 🌍 Shared Endpoints
- `GET /api/shared/dietary-tags/` : View available dietary tags (Vegan, Gluten-Free, etc.) globally. Requires Auth to Create/Modify, but Open to Read.
