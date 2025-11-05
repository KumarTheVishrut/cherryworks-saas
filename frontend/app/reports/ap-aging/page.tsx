'use client';

import { useEffect, useState } from 'react';
import { reportService } from '@/lib/services/reports';
import { Card } from '@/components/ui/card';
import { formatCurrency } from '@/lib/utils/format';

export default function ApAgingReportPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [days, setDays] = useState(30);

  useEffect(() => {
    loadReport();
  }, [days]);

  async function loadReport() {
    try {
      const result = await reportService.getAgingReport(days);
      setData(result);
    } catch (error) {
      console.error('Failed to load report:', error);
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return <div className="text-center py-8">Loading report...</div>;
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-gray-900">AP Aging Report</h1>
        <div className="flex items-center space-x-2">
          <label className="text-sm text-gray-600">Days:</label>
          <input
            type="number"
            value={days}
            onChange={(e) => setDays(Number(e.target.value))}
            className="w-20 px-3 py-2 border border-gray-300 rounded-lg"
            min="1"
            max="365"
          />
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-5 gap-4 mb-6">
        <Card>
          <div className="text-sm font-medium text-gray-500 mb-1">Total Amount</div>
          <div className="text-2xl font-bold text-gray-900">
            {data ? formatCurrency(data.total_amount) : '-'}
          </div>
        </Card>
        <Card>
          <div className="text-sm font-medium text-gray-500 mb-1">0-30 Days</div>
          <div className="text-2xl font-bold text-green-600">
            {data ? formatCurrency(data.aging_buckets['0-30']) : '-'}
          </div>
        </Card>
        <Card>
          <div className="text-sm font-medium text-gray-500 mb-1">31-60 Days</div>
          <div className="text-2xl font-bold text-yellow-600">
            {data ? formatCurrency(data.aging_buckets['31-60']) : '-'}
          </div>
        </Card>
        <Card>
          <div className="text-sm font-medium text-gray-500 mb-1">61-90 Days</div>
          <div className="text-2xl font-bold text-orange-600">
            {data ? formatCurrency(data.aging_buckets['61-90']) : '-'}
          </div>
        </Card>
        <Card>
          <div className="text-sm font-medium text-gray-500 mb-1">90+ Days</div>
          <div className="text-2xl font-bold text-red-600">
            {data ? formatCurrency(data.aging_buckets['90+']) : '-'}
          </div>
        </Card>
      </div>

      <Card title="Summary">
        <p className="text-gray-600">Total invoices: {data?.invoice_count || 0}</p>
      </Card>
    </div>
  );
}

