'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { paymentService } from '@/lib/services/payments';
import { invoiceService } from '@/lib/services/invoices';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';

export default function PaymentProposalsPage() {
  const router = useRouter();
  const [invoices, setInvoices] = useState<any[]>([]);
  const [selectedInvoices, setSelectedInvoices] = useState<string[]>([]);
  const [formData, setFormData] = useState({
    payment_method: 'ach',
    payment_date: new Date().toISOString().split('T')[0],
  });
  const [loading, setLoading] = useState(false);
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    loadInvoices();
  }, []);

  async function loadInvoices() {
    try {
      const data = await invoiceService.getAll({ status: 'approved', limit: 100 });
      setInvoices(data);
    } catch (error) {
      console.error('Failed to load invoices:', error);
    }
  }

  async function handleCreateProposal() {
    if (selectedInvoices.length === 0) {
      alert('Please select at least one invoice');
      return;
    }

    setCreating(true);
    try {
      const proposal = await paymentService.createProposal({
        invoice_ids: selectedInvoices,
        payment_method: formData.payment_method,
        payment_date: formData.payment_date,
      });
      router.push(`/payments?proposal=${proposal.proposal_id}`);
    } catch (error) {
      console.error('Failed to create proposal:', error);
      alert('Failed to create payment proposal');
    } finally {
      setCreating(false);
    }
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Create Payment Proposal</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <Card title="Select Invoices">
            <div className="space-y-2 max-h-96 overflow-y-auto">
              {invoices.map((invoice) => (
                <label
                  key={invoice.id}
                  className="flex items-center p-3 border rounded-lg hover:bg-gray-50 cursor-pointer"
                >
                  <input
                    type="checkbox"
                    checked={selectedInvoices.includes(invoice.id)}
                    onChange={(e) => {
                      if (e.target.checked) {
                        setSelectedInvoices([...selectedInvoices, invoice.id]);
                      } else {
                        setSelectedInvoices(selectedInvoices.filter((id) => id !== invoice.id));
                      }
                    }}
                    className="mr-3"
                  />
                  <div className="flex-1">
                    <div className="font-medium">{invoice.invoice_number}</div>
                    <div className="text-sm text-gray-500">
                      ${invoice.amount.toFixed(2)} • Due: {new Date(invoice.due_date || invoice.invoice_date).toLocaleDateString()}
                    </div>
                  </div>
                </label>
              ))}
            </div>
          </Card>
        </div>

        <div>
          <Card title="Payment Details">
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Payment Method</label>
                <select
                  value={formData.payment_method}
                  onChange={(e) => setFormData({ ...formData, payment_method: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="ach">ACH</option>
                  <option value="wire">Wire Transfer</option>
                  <option value="check">Check</option>
                </select>
              </div>

              <Input
                label="Payment Date"
                type="date"
                value={formData.payment_date}
                onChange={(e) => setFormData({ ...formData, payment_date: e.target.value })}
              />

              <div className="pt-4 border-t">
                <div className="text-sm text-gray-600 mb-2">
                  Selected: {selectedInvoices.length} invoice(s)
                </div>
                <Button onClick={handleCreateProposal} className="w-full" disabled={creating}>
                  {creating ? 'Creating...' : 'Create Proposal'}
                </Button>
              </div>
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}

