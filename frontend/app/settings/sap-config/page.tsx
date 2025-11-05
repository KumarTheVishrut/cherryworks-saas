'use client';

import { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import apiClient from '@/lib/api';
import { useAuthStore } from '@/lib/store/auth-store';

export default function SapConfigPage() {
  const { user } = useAuthStore();
  const [config, setConfig] = useState({
    base_url: '',
    username: '',
    password: '',
    client: '100',
    system_number: '',
  });
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setMessage('');

    try {
      await apiClient.post(`/tenants/${user?.tenant_id}/sap-config`, config);
      setMessage('SAP configuration saved successfully');
    } catch (error: any) {
      setMessage(error.response?.data?.detail || 'Failed to save configuration');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">SAP Configuration</h1>

      <Card className="max-w-2xl">
        <form onSubmit={handleSubmit} className="space-y-6">
          {message && (
            <div
              className={`px-4 py-3 rounded ${
                message.includes('successfully')
                  ? 'bg-green-50 border border-green-200 text-green-700'
                  : 'bg-red-50 border border-red-200 text-red-700'
              }`}
            >
              {message}
            </div>
          )}

          <Input
            label="SAP Base URL"
            type="url"
            value={config.base_url}
            onChange={(e) => setConfig({ ...config, base_url: e.target.value })}
            placeholder="https://your-sap-instance.com"
            required
          />

          <Input
            label="Username"
            type="text"
            value={config.username}
            onChange={(e) => setConfig({ ...config, username: e.target.value })}
            required
          />

          <Input
            label="Password"
            type="password"
            value={config.password}
            onChange={(e) => setConfig({ ...config, password: e.target.value })}
            required
          />

          <Input
            label="Client"
            type="text"
            value={config.client}
            onChange={(e) => setConfig({ ...config, client: e.target.value })}
            required
          />

          <Input
            label="System Number (Optional)"
            type="text"
            value={config.system_number}
            onChange={(e) => setConfig({ ...config, system_number: e.target.value })}
          />

          <Button type="submit" disabled={saving}>
            {saving ? 'Saving...' : 'Save Configuration'}
          </Button>
        </form>
      </Card>

      <Card title="SAP Sync Actions" className="max-w-2xl mt-6">
        <div className="space-y-3">
          <Button
            variant="secondary"
            onClick={async () => {
              try {
                await apiClient.post('/sap/sync-vendors');
                alert('Vendor sync initiated');
              } catch (error) {
                alert('Failed to sync vendors');
              }
            }}
          >
            Sync Vendors from SAP
          </Button>
          <Button
            variant="secondary"
            onClick={async () => {
              try {
                await apiClient.post('/sap/sync-gl-accounts');
                alert('GL accounts sync initiated');
              } catch (error) {
                alert('Failed to sync GL accounts');
              }
            }}
          >
            Sync GL Accounts
          </Button>
          <Button
            variant="secondary"
            onClick={async () => {
              try {
                await apiClient.post('/sap/sync-cost-centers');
                alert('Cost centers sync initiated');
              } catch (error) {
                alert('Failed to sync cost centers');
              }
            }}
          >
            Sync Cost Centers
          </Button>
        </div>
      </Card>
    </div>
  );
}

