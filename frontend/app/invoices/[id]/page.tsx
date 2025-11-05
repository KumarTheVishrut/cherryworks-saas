'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { invoiceService, Invoice } from '@/lib/services/invoices';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { formatCurrency, formatDate, getStatusBadge } from '@/lib/utils/format';

const CURRENCIES = [
  { code: 'USD', name: 'US Dollar', symbol: '$' },
  { code: 'EUR', name: 'Euro', symbol: '€' },
  { code: 'INR', name: 'Indian Rupee', symbol: '₹' },
  { code: 'JPY', name: 'Japanese Yen', symbol: '¥' },
  { code: 'RMB', name: 'Chinese Yuan', symbol: '¥' },
];

export default function InvoiceDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [invoice, setInvoice] = useState<Invoice | null>(null);
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState(false);
  const [editing, setEditing] = useState(false);
  const [editAmount, setEditAmount] = useState('');
  const [editCurrency, setEditCurrency] = useState('USD');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    if (params.id) {
      loadInvoice(params.id as string);
    }
  }, [params.id]);

  useEffect(() => {
    if (invoice) {
      setEditAmount(invoice.amount.toString());
      setEditCurrency(invoice.currency || 'USD');
    }
  }, [invoice]);

  async function loadInvoice(id: string) {
    try {
      const data = await invoiceService.getById(id);
      setInvoice(data);
    } catch (error) {
      console.error('Failed to load invoice:', error);
    } finally {
      setLoading(false);
    }
  }

  async function handleSaveAmount() {
    if (!invoice) return;
    
    setError('');
    setSuccess('');
    setProcessing(true);

    try {
      const amount = parseFloat(editAmount);
      if (isNaN(amount) || amount < 0) {
        setError('Please enter a valid amount');
        setProcessing(false);
        return;
      }

      await invoiceService.update(invoice.id, {
        amount: amount,
        currency: editCurrency,
      });
      
      setSuccess('Invoice updated successfully');
      setEditing(false);
      await loadInvoice(invoice.id);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to update invoice');
    } finally {
      setProcessing(false);
    }
  }

  async function handleProcess() {
    if (!invoice) return;
    setProcessing(true);
    try {
      await invoiceService.process(invoice.id);
      await loadInvoice(invoice.id);
    } catch (error) {
      console.error('Failed to process invoice:', error);
    } finally {
      setProcessing(false);
    }
  }

  async function handleValidate() {
    if (!invoice) return;
    setProcessing(true);
    try {
      await invoiceService.validate(invoice.id);
      await loadInvoice(invoice.id);
    } catch (error) {
      console.error('Failed to validate invoice:', error);
    } finally {
      setProcessing(false);
    }
  }

  async function handleSubmitApproval() {
    if (!invoice) return;
    setProcessing(true);
    try {
      await invoiceService.submitForApproval(invoice.id);
      await loadInvoice(invoice.id);
    } catch (error) {
      console.error('Failed to submit for approval:', error);
    } finally {
      setProcessing(false);
    }
  }

  if (loading) {
    return <div className="text-center py-8">Loading invoice...</div>;
  }

  if (!invoice) {
    return <div className="text-center py-8">Invoice not found</div>;
  }

  const { formatted, colorClass } = getStatusBadge(invoice.status);

  return (
    <div>
      <div className="mb-6">
        <Button variant="outline" onClick={() => router.back()}>
          ← Back
        </Button>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
          {error}
        </div>
      )}

      {success && (
        <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded mb-4">
          {success}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <Card title="Invoice Details">
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium text-gray-500">Invoice Number</label>
                  <p className="text-lg font-semibold">{invoice.invoice_number}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-500">Status</label>
                  <p>
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${colorClass}`}>
                      {formatted}
                    </span>
                  </p>
                </div>
                
                <div>
                  <label className="text-sm font-medium text-gray-500 mb-2 block">Amount</label>
                  {editing ? (
                    <div className="space-y-2">
                      <div className="flex gap-2">
                        <Input
                          type="number"
                          step="0.01"
                          min="0"
                          value={editAmount}
                          onChange={(e) => setEditAmount(e.target.value)}
                          className="flex-1"
                        />
                        <select
                          value={editCurrency}
                          onChange={(e) => setEditCurrency(e.target.value)}
                          className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-gray-900 bg-white cursor-pointer"
                        >
                          {CURRENCIES.map((curr) => (
                            <option key={curr.code} value={curr.code}>
                              {curr.code} - {curr.symbol}
                            </option>
                          ))}
                        </select>
                      </div>
                      <div className="flex gap-2">
                        <Button
                          size="sm"
                          onClick={handleSaveAmount}
                          disabled={processing}
                        >
                          Save
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => {
                            setEditing(false);
                            setEditAmount(invoice.amount.toString());
                            setEditCurrency(invoice.currency || 'USD');
                            setError('');
                            setSuccess('');
                          }}
                        >
                          Cancel
                        </Button>
                      </div>
                    </div>
                  ) : (
                    <div className="flex items-center gap-2">
                      <p className="text-lg font-semibold">{formatCurrency(invoice.amount, invoice.currency)}</p>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => setEditing(true)}
                      >
                        Edit
                      </Button>
                    </div>
                  )}
                </div>
                
                <div>
                  <label className="text-sm font-medium text-gray-500">Currency</label>
                  <p className="text-sm text-gray-900">
                    {CURRENCIES.find(c => c.code === invoice.currency)?.name || invoice.currency}
                  </p>
                </div>
                
                <div>
                  <label className="text-sm font-medium text-gray-500">Invoice Date</label>
                  <p>{formatDate(invoice.invoice_date)}</p>
                </div>
                {invoice.due_date && (
                  <div>
                    <label className="text-sm font-medium text-gray-500">Due Date</label>
                    <p>{formatDate(invoice.due_date)}</p>
                  </div>
                )}
                {invoice.tax_amount && (
                  <div>
                    <label className="text-sm font-medium text-gray-500">Tax Amount</label>
                    <p>{formatCurrency(invoice.tax_amount, invoice.currency)}</p>
                  </div>
                )}
              </div>
              {invoice.notes && (
                <div>
                  <label className="text-sm font-medium text-gray-500">Notes</label>
                  <p className="text-gray-900">{invoice.notes}</p>
                </div>
              )}
            </div>
          </Card>

          {invoice.extracted_data && (
            <Card title="Extracted Data">
              <pre className="bg-gray-50 p-4 rounded text-sm overflow-auto">
                {JSON.stringify(invoice.extracted_data, null, 2)}
              </pre>
            </Card>
          )}
        </div>

        <div className="space-y-6">
          <Card title="Actions">
            <div className="space-y-3">
              {invoice.status === 'extracted' && (
                <>
                  <Button onClick={handleProcess} className="w-full" disabled={processing}>
                    Process Invoice
                  </Button>
                  <Button onClick={handleValidate} variant="secondary" className="w-full" disabled={processing}>
                    Validate
                  </Button>
                </>
              )}
              {invoice.status === 'validated' && (
                <Button onClick={handleSubmitApproval} className="w-full" disabled={processing}>
                  Submit for Approval
                </Button>
              )}
            </div>
          </Card>

          <Card title="Workflow">
            {invoice.approval_workflow ? (
              <div className="space-y-2">
                <p className="text-sm">
                  <span className="font-medium">Status:</span> {invoice.approval_workflow.status}
                </p>
                <p className="text-sm">
                  <span className="font-medium">Step:</span> {invoice.approval_workflow.current_step}
                </p>
              </div>
            ) : (
              <p className="text-sm text-gray-500">No workflow assigned</p>
            )}
          </Card>

          {invoice.sap_document_number && (
            <Card title="SAP Integration">
              <p className="text-sm">
                <span className="font-medium">SAP Doc:</span> {invoice.sap_document_number}
              </p>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
