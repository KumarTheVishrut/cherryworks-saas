from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from bson import ObjectId
from app.core.database import mongodb
from app.core.dependencies import get_current_user, get_tenant_id
from datetime import datetime, timedelta
from decimal import Decimal

router = APIRouter()

@router.get("/ap-aging")
async def get_ap_aging_report(
    days: int = 30,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get AP aging analysis"""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    # Get all invoices
    invoices = await mongodb.database.invoices.find({
        "tenant_id": tenant_id,
        "status": {"$in": ["approved", "posted", "pending_approval"]}
    }).to_list(length=1000)
    
    aging_buckets = {
        "0-30": Decimal("0.00"),
        "31-60": Decimal("0.00"),
        "61-90": Decimal("0.00"),
        "90+": Decimal("0.00")
    }
    
    total_amount = Decimal("0.00")
    
    for invoice in invoices:
        amount = Decimal(str(invoice["amount"]))
        total_amount += amount
        
        due_date = invoice.get("due_date") or invoice["invoice_date"]
        days_past_due = (datetime.utcnow() - due_date).days
        
        if days_past_due <= 30:
            aging_buckets["0-30"] += amount
        elif days_past_due <= 60:
            aging_buckets["31-60"] += amount
        elif days_past_due <= 90:
            aging_buckets["61-90"] += amount
        else:
            aging_buckets["90+"] += amount
    
    return {
        "total_amount": float(total_amount),
        "aging_buckets": {k: float(v) for k, v in aging_buckets.items()},
        "invoice_count": len(invoices)
    }

@router.get("/cash-flow")
async def get_cash_flow_forecast(
    days: int = 30,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get cash flow forecasting"""
    end_date = datetime.utcnow() + timedelta(days=days)
    
    # Get invoices due in the period
    invoices = await mongodb.database.invoices.find({
        "tenant_id": tenant_id,
        "due_date": {"$lte": end_date},
        "status": {"$in": ["approved", "posted"]}
    }).to_list(length=1000)
    
    # Group by date
    cash_flow = {}
    for invoice in invoices:
        due_date = invoice.get("due_date") or invoice["invoice_date"]
        date_key = due_date.strftime("%Y-%m-%d")
        
        if date_key not in cash_flow:
            cash_flow[date_key] = Decimal("0.00")
        
        cash_flow[date_key] += Decimal(str(invoice["amount"]))
    
    return {
        "forecast_days": days,
        "total_outflow": float(sum(cash_flow.values())),
        "daily_outflow": {k: float(v) for k, v in sorted(cash_flow.items())}
    }

@router.get("/vendor-analysis")
async def get_vendor_analysis(
    vendor_id: Optional[str] = None,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get vendor performance analysis"""
    query = {"tenant_id": tenant_id}
    if vendor_id:
        query["vendor_id"] = vendor_id
    
    invoices = await mongodb.database.invoices.find(query).to_list(length=1000)
    
    # Group by vendor
    vendor_stats = {}
    for invoice in invoices:
        vid = invoice["vendor_id"]
        if vid not in vendor_stats:
            vendor_stats[vid] = {
                "total_amount": Decimal("0.00"),
                "invoice_count": 0,
                "paid_count": 0,
                "pending_count": 0
            }
        
        vendor_stats[vid]["total_amount"] += Decimal(str(invoice["amount"]))
        vendor_stats[vid]["invoice_count"] += 1
        
        if invoice["status"] == "paid":
            vendor_stats[vid]["paid_count"] += 1
        elif invoice["status"] in ["pending_approval", "approved", "posted"]:
            vendor_stats[vid]["pending_count"] += 1
    
    # Get vendor names
    result = []
    for vid, stats in vendor_stats.items():
        vendor = await mongodb.database.vendors.find_one({"_id": ObjectId(vid)})
        vendor_name = vendor["name"] if vendor else "Unknown"
        
        result.append({
            "vendor_id": vid,
            "vendor_name": vendor_name,
            "total_amount": float(stats["total_amount"]),
            "invoice_count": stats["invoice_count"],
            "paid_count": stats["paid_count"],
            "pending_count": stats["pending_count"]
        })
    
    return {
        "vendors": sorted(result, key=lambda x: x["total_amount"], reverse=True)
    }

@router.get("/process-metrics")
async def get_process_metrics(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get process metrics"""
    query = {"tenant_id": tenant_id}
    
    if start_date:
        query["created_at"] = {"$gte": datetime.fromisoformat(start_date)}
    if end_date:
        if "created_at" not in query:
            query["created_at"] = {}
        query["created_at"]["$lte"] = datetime.fromisoformat(end_date)
    
    invoices = await mongodb.database.invoices.find(query).to_list(length=1000)
    
    status_counts = {}
    for invoice in invoices:
        status = invoice["status"]
        status_counts[status] = status_counts.get(status, 0) + 1
    
    # Calculate average processing time (simplified)
    total_processing_time = 0
    processed_count = 0
    
    for invoice in invoices:
        if invoice.get("updated_at") and invoice.get("created_at"):
            diff = (invoice["updated_at"] - invoice["created_at"]).total_seconds() / 3600  # hours
            total_processing_time += diff
            processed_count += 1
    
    avg_processing_time = total_processing_time / processed_count if processed_count > 0 else 0
    
    return {
        "total_invoices": len(invoices),
        "status_distribution": status_counts,
        "average_processing_time_hours": round(avg_processing_time, 2)
    }

@router.get("/sla-compliance")
async def get_sla_compliance(
    tenant_id: str = Depends(get_tenant_id)
):
    """Get SLA compliance metrics"""
    approvals = await mongodb.database.approvals.find({
        "tenant_id": tenant_id
    }).to_list(length=1000)
    
    total_approvals = len(approvals)
    on_time = 0
    overdue = 0
    
    for approval in approvals:
        sla_deadline = approval.get("sla_deadline")
        if sla_deadline:
            if datetime.utcnow() <= sla_deadline:
                on_time += 1
            else:
                overdue += 1
    
    compliance_rate = (on_time / total_approvals * 100) if total_approvals > 0 else 0
    
    return {
        "total_approvals": total_approvals,
        "on_time": on_time,
        "overdue": overdue,
        "compliance_rate": round(compliance_rate, 2)
    }

@router.post("/export")
async def export_report(
    report_type: str,
    format: str = "json",
    tenant_id: str = Depends(get_tenant_id)
):
    """Export report data"""
    # This would generate and return report file
    # For now, return placeholder
    return {
        "message": f"Exporting {report_type} report as {format}",
        "download_url": f"/files/report-{report_type}-{datetime.utcnow().timestamp()}.{format}"
    }

