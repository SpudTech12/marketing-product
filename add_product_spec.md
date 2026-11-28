# Add Product Feature — Functional Spec & UI/UX Requirements

## 1. User Workflow

**Entry:** Advertiser Dashboard → "Add Product" button (top-right of product table).

Three ingestion paths (tabs in modal):
1. **Manual Entry** (default): Multi-step modal → submit → product created as Draft.
2. **Bulk Upload**: Upload CSV/JSON → preview parsed rows → confirm → batch create.
3. **API Sync**: Paste endpoint + auth token → fetch → map fields → import.

Steps (Manual): (1) Basic info → (2) Pricing & inventory → (3) Media & links → (4) Review & submit.

## 2. Data Fields

| Field | Type | Required | Constraints |
|---|---|---|---|
| Product Name | string | Yes | 3–150 chars |
| SKU | string | Yes | unique, alphanumeric + hyphens, ≤40 |
| Description | text | No | ≤2000 chars |
| Category | enum/select | Yes | from predefined list |
| Price | decimal | Yes | >0, 2 decimals |
| Stock Quantity | int | Yes | ≥0 |
| Image URLs | url[] | Yes | ≥1, valid HTTPS, ≤5 |
| Landing Page URL | url | Yes | valid HTTPS |
| Tags | string[] | No | ≤10 tags, ≤30 chars each |
| Status | enum | auto | Draft default |

## 3. Interface Design

- **Add Product button**: Primary indigo button, icon + label, opens modal.
- **Product table**: Columns: thumbnail, name, SKU, category, price, stock, status badge, actions (edit/delete). Sortable, paginated, searchable.
- **Multi-step modal**: Stepper header (1/4…4/4), form body, Back/Next/Submit footer. Progress bar. Cancel (X) with unsaved-changes confirm.
- **Bulk upload**: Drag-drop zone, file type chips, preview table with validation errors highlighted, "Import N products" button.
- **API sync**: Form (URL, method, headers, auth), "Test connection", field-mapping dropdowns, import summary.

## 4. Validation Rules

- Required fields block Next/Submit with inline red error + field highlight.
- SKU uniqueness checked server-side; duplicate → "SKU already exists".
- Price must be positive number; reject negatives/NaN.
- URLs must be HTTPS and reachable (async HEAD check, soft warning if unreachable).
- Images: max 5MB each, jpg/png/webp; invalid → row-level error in bulk preview.
- CSV/JSON: max 500 rows; malformed file → reject with parse error message.
- Character limits enforced client-side (maxlength) and server-side.

## 5. State Management

Statuses and badge colors:
- **Draft** (gray): created, not submitted for review.
- **Pending Review** (amber): submitted, awaiting admin approval.
- **Active** (green): approved, live in campaigns.
- **Out of Stock** (red): stock=0, auto-set; reverts to Active when restocked.
- **Rejected** (red-dark): admin rejected; show reason tooltip.

Dashboard behaviors:
- Status filter chips + counts in header.
- Editing an Active product → reverts to Pending Review.
- Low-stock (<5) shows warning icon.
- Real-time status updates via polling every 30s on dashboard load.
- Empty state: illustration + "Add your first product" CTA.
