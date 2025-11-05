# AP Automation Backend

Accounts Payable Automation SaaS backend built with FastAPI and MongoDB.

## Features

- **Authentication & Authorization**: JWT-based authentication with role-based access control
- **Multi-tenant Architecture**: Isolated data per tenant
- **Invoice Processing**: Upload, OCR extraction, validation, and approval workflows
- **Workflow Management**: Configurable approval workflows
- **SAP Integration**: Sync vendors, post invoices and payments to SAP
- **Payment Processing**: Payment proposal generation and execution
- **Reporting & Analytics**: AP aging, cash flow, vendor analysis, and process metrics
- **File Management**: Upload, download, and OCR processing

## Setup

### Option 1: Docker Compose (Recommended)

The easiest way to get started is using Docker Compose:

1. Clone the repository:
```bash
git clone <repository-url>
cd cherryworks/backend
```

2. Set up environment variables (optional, defaults are provided):
```bash
cp .env.example .env
# Edit .env if needed (defaults work for Docker Compose)
```

3. Start all services:
```bash
docker-compose up -d
```

4. Check logs:
```bash
docker-compose logs -f backend
```

5. Stop services:
```bash
docker-compose down
```

6. Stop and remove volumes (clean slate):
```bash
docker-compose down -v
```

The API will be available at:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- MongoDB: localhost:27017

### Option 2: Manual Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. Start MongoDB (if not running):
```bash
# Using Docker
docker run -d -p 27017:27017 --name mongodb \
  -e MONGO_INITDB_ROOT_USERNAME=admin \
  -e MONGO_INITDB_ROOT_PASSWORD=password \
  mongo:7
```

4. Run the application:
```bash
python run.py
```

Or using uvicorn directly:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Docker Commands Reference

```bash
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f backend
docker-compose logs -f mongodb

# Stop services
docker-compose stop

# Start services
docker-compose start

# Restart services
docker-compose restart

# Rebuild after code changes
docker-compose up -d --build

# Remove everything (including volumes)
docker-compose down -v

# Access MongoDB shell
docker exec -it ap_automation_mongodb mongosh -u admin -p password
```

## API Documentation

Once the server is running, access:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/refresh` - Refresh token
- `POST /api/v1/auth/logout` - Logout

### Users
- `POST /api/v1/users/register` - Register user
- `GET /api/v1/users/me` - Get current user
- `PUT /api/v1/users/profile` - Update profile
- `GET /api/v1/users/permissions` - Get permissions

### Tenants
- `POST /api/v1/tenants` - Create tenant
- `GET /api/v1/tenants/{tenant_id}` - Get tenant
- `PUT /api/v1/tenants/{tenant_id}` - Update tenant
- `GET /api/v1/tenants/{tenant_id}/config` - Get config
- `POST /api/v1/tenants/{tenant_id}/sap-config` - Set SAP config

### Vendors
- `GET /api/v1/vendors` - List vendors
- `POST /api/v1/vendors` - Create vendor
- `GET /api/v1/vendors/{vendor_id}` - Get vendor
- `PUT /api/v1/vendors/{vendor_id}` - Update vendor
- `DELETE /api/v1/vendors/{vendor_id}` - Delete vendor
- `POST /api/v1/vendors/sync-sap` - Sync from SAP

### Invoices
- `GET /api/v1/invoices` - List invoices
- `POST /api/v1/invoices/upload` - Upload invoice
- `GET /api/v1/invoices/{invoice_id}` - Get invoice
- `PUT /api/v1/invoices/{invoice_id}` - Update invoice
- `POST /api/v1/invoices/{invoice_id}/process` - Process OCR
- `POST /api/v1/invoices/{invoice_id}/validate` - Validate invoice
- `POST /api/v1/invoices/{invoice_id}/submit-approval` - Submit for approval

### Workflows
- `GET /api/v1/workflows` - List workflows
- `POST /api/v1/workflows` - Create workflow
- `GET /api/v1/workflows/{workflow_id}` - Get workflow
- `PUT /api/v1/workflows/{workflow_id}` - Update workflow

### Approvals
- `GET /api/v1/approvals/pending` - Get pending approvals
- `POST /api/v1/approvals/{approval_id}/approve` - Approve
- `POST /api/v1/approvals/{approval_id}/reject` - Reject
- `POST /api/v1/approvals/{approval_id}/escalate` - Escalate
- `GET /api/v1/approvals/history` - Get approval history

### SAP Integration
- `POST /api/v1/sap/sync-vendors` - Sync vendors
- `POST /api/v1/sap/sync-gl-accounts` - Sync GL accounts
- `POST /api/v1/sap/sync-cost-centers` - Sync cost centers
- `POST /api/v1/sap/post-invoice` - Post invoice
- `GET /api/v1/sap/invoice-status/{sap_doc_number}` - Get invoice status
- `POST /api/v1/sap/post-payment` - Post payment
- `GET /api/v1/sap/payment-status/{payment_doc_number}` - Get payment status

### Payments
- `POST /api/v1/payments/proposals` - Create payment proposal
- `GET /api/v1/payments/proposals/{proposal_id}` - Get proposal
- `POST /api/v1/payments/execute` - Execute payment
- `GET /api/v1/payments` - List payments
- `GET /api/v1/payments/{payment_id}` - Get payment
- `POST /api/v1/payments/{payment_id}/export` - Export payment file
- `GET /api/v1/payments/status/{payment_run_id}` - Get payment run status

### Reports
- `GET /api/v1/reports/ap-aging` - AP aging report
- `GET /api/v1/reports/cash-flow` - Cash flow forecast
- `GET /api/v1/reports/vendor-analysis` - Vendor analysis
- `GET /api/v1/reports/process-metrics` - Process metrics
- `GET /api/v1/reports/sla-compliance` - SLA compliance
- `POST /api/v1/reports/export` - Export report

### Files
- `POST /api/v1/files/upload` - Upload file
- `GET /api/v1/files/{file_id}` - Get file info
- `DELETE /api/v1/files/{file_id}` - Delete file
- `GET /api/v1/files/{file_id}/download` - Download file
- `POST /api/v1/files/{file_id}/ocr` - Process OCR

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── auth.py
│   │       ├── users.py
│   │       ├── tenants.py
│   │       ├── vendors.py
│   │       ├── invoices.py
│   │       ├── workflows.py
│   │       ├── approvals.py
│   │       ├── sap.py
│   │       ├── payments.py
│   │       ├── reports.py
│   │       └── files.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── security.py
│   │   └── dependencies.py
│   ├── models/
│   │   ├── user.py
│   │   ├── tenant.py
│   │   ├── vendor.py
│   │   ├── invoice.py
│   │   ├── workflow.py
│   │   ├── approval.py
│   │   ├── payment.py
│   │   └── file.py
│   └── main.py
├── requirements.txt
├── .env.example
└── run.py
```

## Development

### Environment Variables

- `MONGODB_URL`: MongoDB connection string
- `DATABASE_NAME`: Database name
- `SECRET_KEY`: JWT secret key
- `ALGORITHM`: JWT algorithm (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Access token expiry
- `REFRESH_TOKEN_EXPIRE_DAYS`: Refresh token expiry
- `SAP_BASE_URL`: SAP base URL
- `SAP_USERNAME`: SAP username
- `SAP_PASSWORD`: SAP password
- `SAP_CLIENT`: SAP client number

## Notes

- SAP integration endpoints are placeholders and need actual SAP API implementation
- OCR processing needs to be integrated with an OCR service (e.g., Tesseract, AWS Textract)
- File storage should be configured with S3 or similar cloud storage
- Payment file generation needs bank-specific format implementation

