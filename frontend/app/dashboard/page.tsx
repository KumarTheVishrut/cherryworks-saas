'use client';

import { useEffect, useState } from 'react';
import { invoiceService } from '@/lib/services/invoices';
import { approvalService } from '@/lib/services/approvals';
import { reportService } from '@/lib/services/reports';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { formatCurrency } from '@/lib/utils/format';
import Link from 'next/link';

export default function DashboardPage() {
  const [stats, setStats] = useState({
    totalInvoices: 0,
    pendingApprovals: 0,
    totalAmount: 0,
    overdueInvoices: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadDashboard() {
      try {
        const [invoices, approvals, aging] = await Promise.all([
          invoiceService.getAll({ limit: 1000 }),
          approvalService.getPending(),
          reportService.getAgingReport(30),
        ]);

        const pendingInvoices = invoices.filter((inv: any) => inv.status === 'pending_approval');
        const totalAmount = invoices.reduce((sum: number, inv: any) => sum + (inv.amount || 0), 0);

        setStats({
          totalInvoices: invoices.length,
          pendingApprovals: approvals.length || 0,
          totalAmount,
          overdueInvoices: aging.aging_buckets?.['90+'] || 0,
        });
      } catch (error) {
        console.error('Failed to load dashboard:', error);
      } finally {
        setLoading(false);
      }
    }

    loadDashboard();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <p className="text-gray-600">Loading dashboard...</p>
      </div>
    );
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Dashboard</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <Card>
          <div className="text-sm font-medium text-gray-500 mb-1">Total Invoices</div>
          <div className="text-3xl font-bold text-gray-900">{stats.totalInvoices}</div>
        </Card>

        <Card>
          <div className="text-sm font-medium text-gray-500 mb-1">Pending Approvals</div>
          <div className="text-3xl font-bold text-yellow-600">{stats.pendingApprovals}</div>
          {stats.pendingApprovals > 0 && (
            <Link href="/approvals" className="text-sm text-blue-600 hover:underline mt-2 inline-block">
              Review now →
            </Link>
          )}
        </Card>

        <Card>
          <div className="text-sm font-medium text-gray-500 mb-1">Total Amount</div>
          <div className="text-3xl font-bold text-gray-900">{formatCurrency(stats.totalAmount)}</div>
        </Card>

        <Card>
          <div className="text-sm font-medium text-gray-500 mb-1">Overdue (90+ days)</div>
          <div className="text-3xl font-bold text-red-600">{formatCurrency(stats.overdueInvoices)}</div>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <Card title="Quick Actions">
          <div className="space-y-3">
            <Link href="/invoices/upload">
              <button className="w-full text-left px-4 py-3 bg-blue-50 hover:bg-blue-100 rounded-lg transition-colors">
                <div className="font-medium text-blue-900">Upload Invoice</div>
                <div className="text-sm text-blue-600">Process a new invoice</div>
              </button>
            </Link>
            <Link href="/approvals">
              <button className="w-full text-left px-4 py-3 bg-yellow-50 hover:bg-yellow-100 rounded-lg transition-colors">
                <div className="font-medium text-yellow-900">Review Approvals</div>
                <div className="text-sm text-yellow-600">View pending approvals</div>
              </button>
            </Link>
            <Link href="/payments/proposals">
              <button className="w-full text-left px-4 py-3 bg-green-50 hover:bg-green-100 rounded-lg transition-colors">
                <div className="font-medium text-green-900">Create Payment</div>
                <div className="text-sm text-green-600">Initiate payment run</div>
              </button>
            </Link>
          </div>
        </Card>

        <Card title="Recent Activity">
          <div className="space-y-2">
            <p className="text-sm text-gray-600">Activity feed will appear here</p>
          </div>
        </Card>
      </div>

      <Card title="Organization">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-gray-600 mb-2">Manage your organization and team members</p>
          </div>
          <Link href="/organization">
            <Button>View Organization</Button>
          </Link>
        </div>
      </Card>
    </div>
  );
}

