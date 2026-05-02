# Smart Tourism (TravelBuddy) - Final Project Documentation Report

## 1. Project Overview
Smart Tourism (also branded in code and templates as TravelBuddy / SafeTrip) is a Flask-based web application that combines:
- trip planning and management,
- AI-assisted travel guidance,
- real-time and report-based tourist safety workflows,
- emergency response support through SOS alerts and notifications.

The system is designed for tourists as primary users, with role-based capabilities for admin and authority operations.

## 2. Technology Stack
- Backend framework: Flask
- Database and ORM: SQLite (default) with SQLAlchemy
- Authentication/session management: Flask-Login
- Database migrations: Flask-Migrate
- Email service: Flask-Mail (SMTP-based, Gmail-ready config)
- AI provider support:
  - Groq Chat Completions API
  - OpenRouter Chat Completions API
  - Intelligent demo fallback mode when keys are unavailable
- Weather integration: OpenWeather API
- Frontend: Jinja2 templates, static JavaScript, server-rendered pages

## 3. Application Architecture
### 3.1 App Initialization
The application uses an app factory (`create_app`) with environment-driven configuration for:
- secrets,
- database connection,
- AI API keys,
- weather API key,
- mail settings,
- upload directory setup.

### 3.2 Blueprint-Based Modular Routing
Main route modules:
- `main`: landing, basic register/login/logout
- `auth`: enhanced auth and Digital Tourist ID flow
- `dashboard`: core user dashboard, trip planner, AI endpoints, notes, profile, safety views
- `destination`: destination intelligence and weather insight
- `trips`: additional trip CRUD and lifecycle email notifications
- `safety`: panic button API, location update API, safety dashboard
- `authority`: backend endpoints for authority monitoring and heat-map data API

### 3.3 Core Data Models
The project includes rich model coverage:
- User and identity/safety profile
- Trip, itinerary, trip notes, packing items
- SOS alerts and safety alerts
- Location history tracking
- Geo-fence structures
- Authority users and assignment structures
- Tourist status management
- Emergency contacts
- Incident reports
- System configuration model

## 4. User and Access Features
### 4.1 User Registration and Login
Implemented capabilities include:
- standard registration with secure password hashing,
- duplicate email/username protection,
- login/logout with session management,
- remember-me behavior in enhanced auth flow.

### 4.2 Digital Tourist ID and KYC-Aware Registration
Enhanced registration can capture:
- KYC type and KYC ID,
- travel duration,
- preferred language,
- destination/check-in area,
- emergency contact details,
- consent-style safety and tracking preferences.

When KYC details are provided, the app generates a blockchain-style Digital Tourist ID using SHA-256-based tokenization logic.

### 4.3 Role-Aware Access
Role values in system include tourist, admin, and authority.
Implemented role behavior:
- admin login path restrictions and admin dashboard access checks,
- authority route checks in authority endpoints,
- tourist-protected flows across trip and safety features.

## 5. Dashboard and Trip Planning Features
### 5.1 Tourist Dashboard
The dashboard presents:
- user trip list,
- upcoming/next trip detection,
- navigation entry points to planning, budget, notes, and safety tools.

### 5.2 Trip CRUD and Lifecycle
Available trip capabilities:
- create trip (with destination, dates, budget),
- edit trip details,
- delete trip,
- trip retrieval per current authenticated user.

Trip lifecycle operations trigger email notifications in trip route flows.

### 5.3 Itinerary Builder
Per-trip itinerary management includes:
- add activity (date, optional time, description),
- remove activity,
- grouped display by day,
- AI itinerary suggestions generated from trip context.

### 5.4 Packing List Manager
Packing feature supports:
- manual packing item creation and deletion,
- selection of active trip context,
- AI-generated suggested packing items tailored to destination and duration.

### 5.5 Budget Estimator
Users can enter category-wise estimates (transport, lodging, food, activities).
System returns:
- total budget,
- breakdown by category,
- AI-generated optimization and savings guidance.

### 5.6 Trip Summary and Sharing
Trip summary composes all key planning artifacts:
- trip metadata,
- itinerary,
- packing details,
- notes,
- budget,
- AI suggestions,
- shareable summary link generation.

### 5.7 Trip Notes and Document Uploads
For each trip, users can:
- save/update notes,
- upload supporting documents into configured upload storage.

## 6. AI-Enabled Features
### 6.1 Floating Mini Assistant API
Endpoint provides concise contextual responses using:
- user message,
- short chat history,
- optional geolocation context,
- current time label.

Includes reverse geocoding support (OpenStreetMap Nominatim) for coordinate-to-place context.

### 6.2 Full AI Trip Planner
Dedicated page and API for richer planning conversation with profile and preference context:
- interests,
- travel style,
- pace,
- budget level,
- companion type,
- optional location context.

### 6.3 AI Resilience and Fallback Design
If provider APIs are unavailable or keys are missing:
- demo mode can generate deterministic intelligent mock responses,
- fallback responses remain user-friendly to preserve UX continuity.

## 7. Destination Intelligence Features
Destination search allows users to request:
- AI-generated destination overview for first-time visitors,
- weather snapshot retrieval via OpenWeather integration,
- optional date-aware request parameters.

## 8. Safety and Emergency System Features
### 8.1 Safety Dashboard
The safety dashboard aggregates:
- recent personal safety alerts,
- current status data,
- recent location updates,
- score and alert counts.

### 8.2 Panic Button and SOS Workflows
Two SOS-related flows exist:
- `/safety/api/panic_button` (SafetyAlert + status escalation + emergency email)
- `/send-sos` (SOSAlert + emergency contact email dispatch)

Both persist incident data and trigger immediate communication flows when emergency contact email is available.

### 8.3 Real-Time Location Updates
Location API stores per-user tracking points and updates current tourist status with last-seen coordinates when real-time tracking is enabled.

### 8.4 Safety Alert Reporting
Users can manually report safety incidents by submitting:
- alert type,
- coordinates,
- optional details.

### 8.5 Safety Map
Safety map feature prepares geospatial alert payloads for mapping UI visualization from alert history.

### 8.6 Safety Preferences
Users can configure:
- tracking enablement,
- preferred language,
- emergency contact details.

## 9. Administrative and Authority Features
### 9.1 Admin Dashboard
Admin-specific flows include:
- customer/tourist listing,
- recent SOS review,
- active SOS filtering,
- SOS resolution action.

### 9.2 Authority Monitoring Endpoints
Authority routes support:
- authority-level dashboard statistics,
- tourist detail lookup,
- recent alert visibility,
- location heat-map API payload generation.

Note: authority route handlers are implemented; corresponding authority templates referenced by those routes should be validated against template availability in deployment.

## 10. Notification and Communication Features
### 10.1 Email Notifications Implemented
- registration success email
- trip created email
- trip updated email
- trip deleted email
- pre-trip reminder function (scheduler-ready)
- SOS emergency alert email

### 10.2 Centralized Utility Support
Utility module encapsulates:
- email send function (`send_email`),
- AI API access (`call_llm_api`),
- weather retrieval (`get_weather`),
- demo AI response generation (`call_llm_demo`).

## 11. Data Persistence and Security Practices
Implemented protections and reliability patterns include:
- password hashing via Werkzeug utilities,
- login-required guards for protected endpoints,
- ownership checks for user-bound resources (trip, itinerary, notes, packing),
- role checks for admin/authority routes,
- DB transaction handling with rollback on error in major write operations,
- secure filename handling for uploads.

## 12. Deployment and Runtime Behavior
- App bootstraps through `run.py` using app factory.
- Database tables are auto-created in app context (`db.create_all`) during local run.
- Default DB fallback uses local SQLite if env DB URL is absent.
- Environment variables configure all external integrations.

## 13. Key End-User Journey Coverage
The project currently supports this full travel lifecycle:
1. User onboarding and profile/safety setup.
2. Destination exploration and weather understanding.
3. Trip creation with budget, itinerary, and packing support.
4. AI-assisted planning via mini assistant and full planner.
5. In-trip safety operations (tracking, alert reporting, panic/SOS).
6. Post-plan management through notes, summary, and dashboard history.

## 14. Project Strengths (Documentation Summary)
- Strong blend of tourism planning and safety operations in one platform.
- Practical AI integrations with graceful fallback behavior.
- Multi-role structure ready for governance workflows.
- Real-time and manual safety mechanisms coexisting in same system.
- Email-driven communications that improve responsiveness and trust.

## 15. Recommended Next Documentation Additions
For production-grade documentation, add:
- endpoint reference table (method, path, auth, request/response schema),
- ER diagram from SQLAlchemy models,
- scheduler/cron setup guide for reminder jobs,
- role-permission matrix,
- test coverage report and QA checklist,
- deployment profile examples (`.env`, mail setup, API key handling).

---
Prepared as the final feature-oriented documentation report for the Smart Tourism project.
