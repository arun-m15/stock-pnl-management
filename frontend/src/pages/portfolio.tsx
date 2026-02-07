'use client';

import React, { useState, useEffect } from 'react';
import { useApi } from '@/hooks/useApi';
import { StatementUploader } from '@/components/StatementUploader';

interface Position {
  id: string;
  stock_symbol: string;
  stock_name: string;
  quantity: number;
  avg_buy_price: number;
  current_price: number;
  unrealized_pnl: number;
  unrealized_pnl_percent: number;
}

export default function PortfolioPage() {
  const { apiCall } = useApi();
  const [positions, setPositions] = useState<Position[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchPositions = async () => {
      try {
        const response = await apiCall('GET', '/positions');
        setPositions(response);
      } catch (error) {
        console.error('Failed to fetch positions');
      } finally {
        setLoading(false);
      }
    };

    fetchPositions();
  }, []);

  const totalInvested = positions.reduce((sum, p) => sum + (p.avg_buy_price * p.quantity), 0);
  const totalCurrent = positions.reduce((sum, p) => sum + (p.current_price * p.quantity), 0);
  const totalUnrealized = positions.reduce((sum, p) => sum + p.unrealized_pnl, 0);

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">Portfolio & Holdings</h1>

        {/* Summary Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-white p-6 rounded-lg shadow">
            <p className="text-sm text-gray-600">Total Invested</p>
            <p className="text-3xl font-bold">₹{totalInvested.toFixed(2)}</p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow">
            <p className="text-sm text-gray-600">Current Value</p>
            <p className="text-3xl font-bold">₹{totalCurrent.toFixed(2)}</p>
          </div>
          <div className={`bg-white p-6 rounded-lg shadow`}>
            <p className="text-sm text-gray-600">Unrealized P&L</p>
            <p className={`text-3xl font-bold ${totalUnrealized >= 0 ? 'text-green-600' : 'text-red-600'}`}>
              ₹{totalUnrealized.toFixed(2)}
            </p>
          </div>
        </div>

        {/* Holdings Table */}
        <div className="bg-white rounded-lg shadow overflow-hidden mb-8">
          <div className="p-6 border-b">
            <h2 className="text-xl font-semibold">Current Holdings</h2>
          </div>

          {loading ? (
            <div className="p-6 text-center text-gray-500">Loading positions...</div>
          ) : positions.length === 0 ? (
            <div className="p-6 text-center text-gray-500">No open positions</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50 border-b">
                  <tr>
                    <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Symbol</th>
                    <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Name</th>
                    <th className="px-6 py-3 text-right text-sm font-semibold text-gray-700">Quantity</th>
                    <th className="px-6 py-3 text-right text-sm font-semibold text-gray-700">Avg Buy</th>
                    <th className="px-6 py-3 text-right text-sm font-semibold text-gray-700">Current</th>
                    <th className="px-6 py-3 text-right text-sm font-semibold text-gray-700">Unrealized P&L</th>
                    <th className="px-6 py-3 text-right text-sm font-semibold text-gray-700">Return %</th>
                  </tr>
                </thead>
                <tbody>
                  {positions.map((position) => (
                    <tr key={position.id} className="border-b hover:bg-gray-50">
                      <td className="px-6 py-4 font-semibold">{position.stock_symbol}</td>
                      <td className="px-6 py-4 text-gray-600">{position.stock_name}</td>
                      <td className="px-6 py-4 text-right">{position.quantity}</td>
                      <td className="px-6 py-4 text-right">₹{position.avg_buy_price.toFixed(2)}</td>
                      <td className="px-6 py-4 text-right">₹{position.current_price.toFixed(2)}</td>
                      <td className={`px-6 py-4 text-right font-semibold ${position.unrealized_pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                        ₹{position.unrealized_pnl.toFixed(2)}
                      </td>
                      <td className={`px-6 py-4 text-right font-semibold ${position.unrealized_pnl_percent >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {position.unrealized_pnl_percent.toFixed(2)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Upload Statement */}
        <StatementUploader />

        {/* Back to Dashboard */}
        <div className="mt-8">
          <a href="/dashboard" className="text-indigo-600 hover:text-indigo-900 font-semibold">
            ← Back to Dashboard
          </a>
        </div>
      </div>
    </div>
  );
}
