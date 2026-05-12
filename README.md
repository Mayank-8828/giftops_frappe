# 🎁 GiftOps — Frappe App

**Corporate Gifting Operations Management** for ERPNext.

End-to-end lifecycle management: Inquiry → Procurement → Receiving/QC → Packing → Delivery.

---

## What This App Adds

### Custom DocTypes (Unique to Gifting)
| DocType | Purpose |
|---|---|
| **Gift Inquiry** | Multi-option client inquiry with stage pipeline |
| **Gift Option** | A proposal option with items, costing & pricing |
| **Gift Option Item** | Child: individual gift items in an option |

### Custom Fields on Built-in ERPNext DocTypes
| DocType | Fields Added |
|---|---|
| **Sales Order** | `gift_inquiry`, `gift_option`, `occasion`, `delivery_deadline`, `procurement_stage`, `boss_approval_status`, packing progress fields |
| **Purchase Order** | `gift_inquiry` (traceability link) |
| **Delivery Note** | `gift_inquiry` (traceability link) |
| **Quality Inspection** | `gift_inquiry` (traceability link) |

### Uses Built-in ERPNext Modules As-Is
- **Customer** — Client master data
- **Supplier** — Vendor master data
- **Item** — Product catalog
- **Sales Order** — Gift Order (Stages 2-5)
- **Purchase Order** — Vendor procurement
- **Purchase Receipt** — Goods receiving
- **Quality Inspection** — QC checks
- **BOM** — Packing specifications
- **Work Order** — Packing execution
- **Delivery Note** — Shipment tracking
- **Payment Entry** — Client & supplier payments

### Custom Roles
`Sales Executive` · `Gifting Artist` · `Procurement Manager` · `Warehouse Manager` · `Packing Team` · `Delivery Team` · `Finance Manager`

### API Endpoints
| Endpoint | Purpose |
|---|---|
| `giftops.giftops.api.inquiry.convert_inquiry_to_sales_order` | Convert Won inquiry → Sales Order |
| `giftops.giftops.api.inquiry.approve_procurement` | Boss approves final costing |
| `giftops.giftops.api.inquiry.reject_procurement` | Boss rejects costing |
| `giftops.giftops.api.inquiry.update_packing_progress` | Update packed units |
| `giftops.giftops.api.inquiry.get_dashboard_stats` | Dashboard aggregation |

---

## Installation

### Prerequisites
- Frappe Bench (v15+)
- ERPNext (v15+) installed on your site

### Step 1: Get the App

```bash
# From local path
bench get-app /path/to/giftops_frappe

# OR from Git (after pushing to GitHub)
bench get-app https://github.com/Mayank-8828/giftops_frappe.git
```

### Step 2: Install on Your Site

```bash
bench --site your-site-name install-app giftops
```

This will:
- ✅ Create the Gift Inquiry, Gift Option, Gift Option Item DocTypes
- ✅ Add custom fields to Sales Order, Purchase Order, Delivery Note, Quality Inspection
- ✅ Create 7 custom roles (Sales Executive, Gifting Artist, etc.)
- ✅ Add the GiftOps Workspace to the sidebar

### Step 3: Run Migrations

```bash
bench --site your-site-name migrate
```

### Step 4: Verify

1. Open your Frappe site
2. Search for "GiftOps" in the sidebar — you should see the workspace
3. Try creating a Gift Inquiry

---

## Business Flow

```
Gift Inquiry (Custom)
    ↓ [Won + Advance Paid]
Sales Order (ERPNext built-in + custom fields)
    ↓ [Boss Approves Costing]
Purchase Order (ERPNext built-in)
    ↓ [Supplier Delivers]
Purchase Receipt (ERPNext built-in)
    ↓ [QC Check]
Quality Inspection (ERPNext built-in)
    ↓ [Pack Gifts]
BOM + Work Order (ERPNext built-in)
    ↓ [Ship]
Delivery Note (ERPNext built-in)
    ↓ [Collect Balance]
Payment Entry (ERPNext built-in)
    ↓
✅ Order Complete
```

---

## React Frontend Integration

To connect your existing GiftOps React app:

```bash
# In your React project
npm install frappe-react-sdk
```

```typescript
// vite.config.ts — add proxy
server: {
  proxy: {
    '^/(app|api|assets|files)(/.*)?': {
      target: 'http://your-frappe-site:8000',
      changeOrigin: true,
    },
  },
}
```

```tsx
// Replace localStorage calls with API calls
import { useFrappeGetDocList, useFrappeCreateDoc } from 'frappe-react-sdk';

// Example: Fetch inquiries
const { data } = useFrappeGetDocList('Gift Inquiry', {
  fields: ['name', 'customer_name', 'inquiry_stage', 'quoted_amount'],
  filters: [['inquiry_stage', '!=', 'Lost']],
  orderBy: { field: 'creation', order: 'desc' },
});
```

---

## License

MIT
