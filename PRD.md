# Product Requirements Document (PRD): Book a Demo Modal & Admin Management

**Product:** Kelra (NeoPOS)  
**Target Module:** `website` app ([website/models.py](website/models.py), [website/views.py](website/views.py), [website/urls.py](website/urls.py), [website/admin.py](website/admin.py), [templates/website/index.html](templates/website/index.html))  
**Status:** Draft / Ready for Implementation  
**Date:** 2026-11-29  

---

## 1. Overview & Problem Statement
Currently, clicking the **Book a Demo** button in the hero section of the landing page ([templates/website/index.html](templates/website/index.html)) navigates away to `/contact/`, and the bottom `#contact` demo form only triggers a static browser `alert(...)` without persisting any data.

Visitors cannot select a preferred demo date, time slot, or demo format directly from the hero section, and administrators have no way to view, filter, or manage incoming demo requests in the Admin Panel (`/admin/`).

---

## 2. Goals & Non-Goals

### Goals
- **Frictionless Booking:** Clicking **Book a Demo** in the hero section opens an interactive, mobile-responsive modal directly on the page.
- **Structured Scheduling:** Allow prospects to enter their contact/business details and choose a **preferred date**, **time slot**, and **demo mode** (Online Video, Phone Call, or In-Store Visit).
- **Database Persistence:** Save every submitted request in Django's database (`DemoRequest` model) via a CSRF-protected endpoint.
- **Admin Panel Visibility & Workflow:** Surface all demo requests in the Django Admin (`/admin/`) with search, filtering, status badges, inline status updates, and bulk actions.
- **Consistent Capture:** Wire the existing `#contact` demo form on [templates/website/index.html](templates/website/index.html) (and optionally [templates/website/contact.html](templates/website/contact.html)) to save into the same `DemoRequest` model.

### Non-Goals (Phase 1)
- Automated Google Calendar / Zoom link generation.
- Automated SMS or email notifications (can be added as a Phase 2 enhancement).
- Real-time slot locking across concurrent users (Phase 1 captures preferred slots for admin confirmation).

---

## 3. User Personas & Flows

### A. Prospective Store Owner (Public Visitor)
1. Lands on `/` and clicks **Book a Demo** in the hero section.
2. Modal opens smoothly over the page without losing scroll position.
3. Visitor fills in:
   - Full Name, Business / Store Name, Mobile / WhatsApp, optional Email
   - Business Type (e.g., Grocery / Mart, Restaurant / Cafe, Bakery, Boutique, Wholesale, Other)
   - Preferred Date (`date` picker, minimum today)
   - Preferred Time Slot (selectable slot pills or dropdown)
   - Demo Mode (Online Video Demo, Phone Consultation, In-Store Visit)
   - Optional Notes / Questions
4. Clicks **Confirm Demo Request**.
5. Button enters loading state → request saves via `POST /book-demo/` → modal transitions to a confirmation view displaying the booked date, time slot, and reference ID.

### B. Admin / Sales Coordinator (Django Admin)
1. Logs into `/admin/` (styled with `django-jazzmin`).
2. Opens **Website → Demo Requests**.
3. Views incoming requests sorted newest-first, filters by `status` (`Pending`, `Confirmed`, `Completed`, `Cancelled`), `preferred_date`, `demo_mode`, or `business_type`.
4. Updates `status` directly from the list view or detail page, records internal `admin_notes`, and uses bulk actions (*Mark as Confirmed*, *Mark as Completed*).

---

## 4. Functional Requirements

| ID | Requirement | Details |
|----|-------------|---------|
| **FR-1** | Modal Trigger | Clicking **Book a Demo** in the hero section opens the `#demoBookingModal` dialog instead of navigating to `/contact/`. |
| **FR-2** | Required Fields | `full_name`, `business_name`, `phone`, `preferred_date`, `preferred_time_slot`, and `demo_mode` are required. |
| **FR-3** | Optional Fields | `email`, `business_type` (defaults to `"retail"` / `"other"` if omitted), and `message`. |
| **FR-4** | Date Validation | Both client (`min` attribute) and server reject past dates (`preferred_date < today`). |
| **FR-5** | Phone Validation | Basic server-side validation allowing digits, `+`, `-`, spaces, and parentheses (7–20 chars). |
| **FR-6** | AJAX Submission | Form submits via `fetch()` with `X-CSRFToken` (`sahajpos_csrf_v2` / form `csrfmiddlewaretoken`) and prevents duplicate double-clicks while in flight. |
| **FR-7** | Inline Error Handling | Validation errors returned by the backend are displayed cleanly inside the modal without clearing user input. |
| **FR-8** | Confirmation State | On HTTP `200`/`201`, show a success state inside the modal with the submitted date, time slot, demo mode, and a **Done** button. |
| **FR-9** | Modal Accessibility | Supports closing via `×` button, backdrop click, and `Escape` key; locks background body scroll while open. |
| **FR-10** | Admin Panel Integration | `DemoRequest` registered in [website/admin.py](website/admin.py) with list display, filters, search, inline status editing, date hierarchy, and bulk status actions. |

---

## 5. Data Model (`website/models.py`)

Model: `DemoRequest`

| Field | Type | Constraints / Choices |
|-------|------|-----------------------|
| `full_name` | `CharField(max_length=120)` | Required |
| `business_name` | `CharField(max_length=150)` | Required |
| `business_type` | `CharField(max_length=30)` | Choices: `grocery`, `restaurant_cafe`, `bakery`, `boutique`, `electronics`, `wholesale`, `other` |
| `phone` | `CharField(max_length=25)` | Required |
| `email` | `EmailField` | `blank=True, null=True` |
| `preferred_date` | `DateField` | Required (default today+1 or user-chosen, `>= today`) |
| `preferred_time_slot` | `CharField(max_length=30)` | Choices: `10:00-12:00` (`10:00 AM - 12:00 PM`), `12:00-14:00` (`12:00 PM - 2:00 PM`), `14:00-16:00` (`2:00 PM - 4:00 PM`), `16:00-18:00` (`4:00 PM - 6:00 PM`) |
| `demo_mode` | `CharField(max_length=20)` | Choices: `video` (`Online Video Demo`), `phone` (`Phone Call`), `in_person` (`In-Store Visit`), default `video` |
| `message` | `TextField` | `blank=True` |
| `status` | `CharField(max_length=20)` | Choices: `pending`, `confirmed`, `completed`, `cancelled`, default `pending` |
| `admin_notes` | `TextField` | `blank=True` |
| `created_at` | `DateTimeField(auto_now_add=True)` | Auto timestamp |
| `updated_at` | `DateTimeField(auto_now=True)` | Auto timestamp |

---

## 6. API / Endpoint Specification

### `POST /book-demo/` (`name="book_demo"`)
- **Auth:** Public (CSRF-protected).
- **Content-Type:** `application/json` or `application/x-www-form-urlencoded` / `multipart/form-data`.
- **Success Response (`201 Created`):**
```json
{
  "ok": true,
  "id": 12,
  "message": "Your demo has been scheduled.",
  "data": {
    "full_name": "Aarav Shrestha",
    "business_name": "Kathmandu Fresh Mart",
    "preferred_date": "2026-12-01",
    "preferred_time_slot": "10:00 AM - 12:00 PM",
    "demo_mode": "Online Video Demo"
  }
}
```
- **Validation Error Response (`400 Bad Request`):**
```json
{
  "ok": false,
  "errors": {
    "preferred_date": ["Please choose today or a future date."],
    "phone": ["Enter a valid mobile or WhatsApp number."]
  }
}
```

---

## 7. Admin Panel Specification (`website/admin.py`)

`DemoRequestAdmin(admin.ModelAdmin)`:
- **`list_display`:** `id`, `full_name`, `business_name`, `phone`, `business_type`, `preferred_date`, `preferred_time_slot`, `demo_mode`, `status`, `created_at`
- **`list_filter`:** `status`, `demo_mode`, `business_type`, `preferred_date`, `created_at`
- **`search_fields`:** `full_name`, `business_name`, `phone`, `email`, `message`
- **`list_editable`:** `status`
- **`ordering`:** `("-created_at",)`
- **`date_hierarchy`:** `"preferred_date"`
- **`readonly_fields`:** `("created_at", "updated_at")`
- **Custom Admin Actions:**
  - `mark_confirmed` — Set selected requests to `confirmed`
  - `mark_completed` — Set selected requests to `completed`
  - `mark_cancelled` — Set selected requests to `cancelled`

---

## 8. UI / UX & Responsive Design
- **Partial Template:** [templates/website/_demo_modal.html](templates/website/_demo_modal.html) included cleanly in [templates/website/index.html](templates/website/index.html) (and reusable on other public pages such as `about.html`, `pricing.html`, `pos_showcase.html`).
- **Styling:** Matches Kelra's public design tokens (`#4f46e5`, `#6d28d9`, `#10b981`, `#0f172a`, `Outfit` + `Inter`).
- **Mobile View (`<= 640px`):**
  - Modal fills `calc(100vw - 24px)` with `max-height: 92dvh` and scrollable modal body (`overflow-y: auto`).
  - Two-column form rows collapse to 1 column (`1fr`).
  - Time slot pills wrap cleanly (`grid-template-columns: repeat(2, 1fr)` on mobile).

---

## 9. Implementation Checklist
1. Add `DemoRequest` model in [website/models.py](website/models.py) and `DemoRequestForm` in `website/forms.py`.
2. Run `python manage.py makemigrations website` and `python manage.py migrate`.
3. Add `book_demo_view` in [website/views.py](website/views.py) and route `/book-demo/` in [website/urls.py](website/urls.py).
4. Register `DemoRequestAdmin` in [website/admin.py](website/admin.py).
5. Build [templates/website/_demo_modal.html](templates/website/_demo_modal.html) and wire the Hero **Book a Demo** button (and `#contact` form) in [templates/website/index.html](templates/website/index.html).
6. Add unit tests in [website/tests.py](website/tests.py) covering valid submission, past-date rejection, missing required fields, and admin registration.

---

## 10. Acceptance Criteria
- Clicking **Book a Demo** on `/` opens the booking modal without leaving the page.
- Submitting valid details with a chosen date, time slot, and demo mode returns HTTP `201`, creates a `DemoRequest` row in SQLite, and shows confirmation inside the modal.
- Submitting a past date or missing required fields returns HTTP `400` with clear inline errors.
- Submitted requests appear immediately under **Demo Requests** in `/admin/` with working search, filters, inline status updates, and bulk actions.
- The modal renders cleanly with zero horizontal overflow on both desktop (`1280px`) and mobile (`375px`) viewports.
