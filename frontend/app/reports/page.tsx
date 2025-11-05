'use client';

import { useState } from 'react';
import { reportService } from '@/lib/services/reports';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { formatCurrency } from '@/lib/utils/format';
import Link from 'next/link';

export default function ReportsPage() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Reports</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <Card title="AP Aging Report">
          <p className="text-gray-600 mb-4">Analyze accounts payable aging by date ranges</p>
          <Link href="/reports/ap-aging">
            <Button className="w-full">View Report</Button>
          </Link>
        </Card>

        <Card title="Cash Flow Forecast">
          <p className="text-gray-600 mb-4">Forecast cash flow based on payment schedules</p>
          <Link href="/reports/cash-flow">
            <Button className="w-full">View Report</Button>
          </Link>
        </Card>

        <Card title="Vendor Analysis">
          <p className="text-gray-600 mb-4">Performance metrics and analysis by vendor</p>
          <Link href="/reports/vendor-analysis">
            <Button className="w-full">View Report</Button>
          </Link>
        </Card>

        <Card title="Process Metrics">
          <p className="text-gray-600 mb-4">Track processing times and efficiency metrics</p>
          <Link href="/reports/process-metrics">
            <Button className="w-full">View Report</Button>
          </Link>
        </Card>

        <Card title="SLA Compliance">
          <p className="text-gray-600 mb-4">Monitor service level agreement compliance</p>
          <Link href="/reports/sla-compliance">
            <Button className="w-full">View Report</Button>
          </Link>
        </Card>
      </div>
    </div>
  );
}

