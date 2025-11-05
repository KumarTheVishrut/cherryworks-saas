'use client';

import { useEffect, useState } from 'react';
import { approvalService, Approval } from '@/lib/services/approvals';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { formatDate } from '@/lib/utils/format';
import Link from 'next/link';

export default function ApprovalsPage() {
  const [approvals, setApprovals] = useState<Approval[]>([]);
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState<string | null>(null);

  useEffect(() => {
    loadApprovals();
  }, []);

  async function loadApprovals() {
    try {
      const data = await approvalService.getPending();
      setApprovals(data);
    } catch (error) {
      console.error('Failed to load approvals:', error);
    } finally {
      setLoading(false);
    }
  }

  async function handleApprove(id: string) {
    setProcessing(id);
    try {
      await approvalService.approve(id);
      await loadApprovals();
    } catch (error) {
      console.error('Failed to approve:', error);
    } finally {
      setProcessing(null);
    }
  }

  async function handleReject(id: string) {
    const comment = prompt('Enter rejection reason:');
    if (!comment) return;

    setProcessing(id);
    try {
      await approvalService.reject(id, comment);
      await loadApprovals();
    } catch (error) {
      console.error('Failed to reject:', error);
    } finally {
      setProcessing(null);
    }
  }

  if (loading) {
    return <div className="text-center py-8">Loading approvals...</div>;
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Pending Approvals</h1>

      {approvals.length === 0 ? (
        <Card>
          <p className="text-center py-8 text-gray-600">No pending approvals</p>
        </Card>
      ) : (
        <div className="space-y-4">
          {approvals.map((approval) => (
            <Card key={approval.id}>
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="flex items-center space-x-4 mb-2">
                    <h3 className="text-lg font-semibold">Invoice #{approval.invoice_id}</h3>
                    <span className="px-2 py-1 text-xs font-medium rounded-full bg-yellow-100 text-yellow-800">
                      Step {approval.step_number + 1}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mb-2">
                    Created: {formatDate(approval.created_at)}
                  </p>
                  {approval.sla_deadline && (
                    <p className="text-sm text-gray-600">
                      Deadline: {formatDate(approval.sla_deadline)}
                    </p>
                  )}
                </div>
                <div className="flex space-x-2">
                  <Link href={`/invoices/${approval.invoice_id}`}>
                    <Button variant="outline">View Invoice</Button>
                  </Link>
                  <Button
                    onClick={() => handleApprove(approval.id)}
                    disabled={processing === approval.id}
                  >
                    {processing === approval.id ? 'Processing...' : 'Approve'}
                  </Button>
                  <Button
                    variant="danger"
                    onClick={() => handleReject(approval.id)}
                    disabled={processing === approval.id}
                  >
                    Reject
                  </Button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

