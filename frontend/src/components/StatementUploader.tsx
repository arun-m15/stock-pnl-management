'use client';

import React, { useState } from 'react';
import { useApi } from '@/hooks/useApi';

interface StatementUploadProps {
  onSuccess?: () => void;
}

export const StatementUploader: React.FC<StatementUploadProps> = ({ onSuccess }) => {
  const { apiCall } = useApi();
  const [file, setFile] = useState<File | null>(null);
  const [brokerName, setBrokerName] = useState('groww');
  const [loading, setLoading] = useState(false);
  const [preview, setPreview] = useState<any>(null);
  const [errors, setErrors] = useState<string[]>([]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;

    setLoading(true);
    setErrors([]);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('broker_name', brokerName);

      const response = await apiCall('POST', '/statements/upload', formData);
      
      setPreview(response.preview);
      setErrors(response.errors || []);

      if (onSuccess && !response.errors?.length) {
        setTimeout(onSuccess, 1000);
      }
    } catch (err: any) {
      setErrors([err.message]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold mb-6">Upload Statement</h2>

      {errors.length > 0 && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
          <h4 className="font-semibold text-red-800 mb-2">Errors Found:</h4>
          <ul className="list-disc list-inside text-red-700">
            {errors.map((error, idx) => (
              <li key={idx}>{error}</li>
            ))}
          </ul>
        </div>
      )}

      <form onSubmit={handleUpload} className="space-y-4">
        {/* Broker Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700">Broker</label>
          <select
            value={brokerName}
            onChange={(e) => setBrokerName(e.target.value)}
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm border p-2"
          >
            <option value="groww">Groww</option>
            <option value="zerodha">Zerodha</option>
            <option value="other">Other</option>
          </select>
        </div>

        {/* File Upload */}
        <div>
          <label className="block text-sm font-medium text-gray-700">Statement File</label>
          <input
            type="file"
            accept=".pdf,.csv,.xlsx,.xls"
            onChange={handleFileChange}
            className="mt-1 block w-full"
            required
          />
          <p className="text-xs text-gray-500 mt-1">Supported: PDF, CSV, XLSX</p>
        </div>

        <button
          type="submit"
          disabled={!file || loading}
          className="w-full bg-indigo-600 text-white py-3 rounded-lg font-semibold hover:bg-indigo-700 disabled:opacity-50"
        >
          {loading ? 'Uploading...' : 'Upload Statement'}
        </button>
      </form>

      {/* Preview */}
      {preview && (
        <div className="mt-6 pt-6 border-t">
          <h3 className="text-lg font-semibold mb-4">Preview</h3>
          <p className="text-sm text-gray-600 mb-4">
            {preview.total_trades} trades extracted. Review below before approving:
          </p>

          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead>
                <tr className="bg-gray-50">
                  <th className="px-4 py-2 text-left text-sm font-semibold">Symbol</th>
                  <th className="px-4 py-2 text-left text-sm font-semibold">Action</th>
                  <th className="px-4 py-2 text-left text-sm font-semibold">Qty</th>
                  <th className="px-4 py-2 text-left text-sm font-semibold">Price</th>
                  <th className="px-4 py-2 text-left text-sm font-semibold">Date</th>
                </tr>
              </thead>
              <tbody>
                {preview.trades?.slice(0, 5).map((trade: any, idx: number) => (
                  <tr key={idx} className="border-b">
                    <td className="px-4 py-2 text-sm">{trade.stock_symbol}</td>
                    <td className="px-4 py-2 text-sm">{trade.action}</td>
                    <td className="px-4 py-2 text-sm">{trade.quantity}</td>
                    <td className="px-4 py-2 text-sm">₹{trade.price.toFixed(2)}</td>
                    <td className="px-4 py-2 text-sm">{trade.trade_date}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
