'use client';

import React, { useState } from 'react';
import { useApi } from '@/hooks/useApi';

interface TradeFormProps {
  onSuccess?: () => void;
}

export const TradeEntryForm: React.FC<TradeFormProps> = ({ onSuccess }) => {
  const { apiCall } = useApi();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [formData, setFormData] = useState({
    stock_symbol: '',
    stock_name: '',
    action: 'buy' as const,
    trade_type: 'intraday' as const,
    quantity: 1,
    buy_price: 0,
    sell_price: 0,
    trade_date: new Date().toISOString(),
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: name === 'quantity' || name === 'buy_price' || name === 'sell_price' 
        ? parseFloat(value) 
        : value
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      await apiCall('POST', '/trades', formData);
      setFormData({
        stock_symbol: '',
        stock_name: '',
        action: 'buy',
        trade_type: 'intraday',
        quantity: 1,
        buy_price: 0,
        sell_price: 0,
        trade_date: new Date().toISOString(),
      });
      if (onSuccess) onSuccess();
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white p-6 rounded-lg shadow-lg">
      <h2 className="text-2xl font-bold mb-6">Add Trade (< 10 seconds)</h2>

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Stock Symbol */}
        <div>
          <label className="block text-sm font-medium text-gray-700">Stock Symbol</label>
          <input
            type="text"
            name="stock_symbol"
            value={formData.stock_symbol}
            onChange={handleChange}
            placeholder="e.g., TCS"
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 border p-2"
            required
          />
        </div>

        {/* Stock Name */}
        <div>
          <label className="block text-sm font-medium text-gray-700">Stock Name</label>
          <input
            type="text"
            name="stock_name"
            value={formData.stock_name}
            onChange={handleChange}
            placeholder="e.g., Tata Consultancy Services"
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 border p-2"
            required
          />
        </div>

        {/* Action */}
        <div>
          <label className="block text-sm font-medium text-gray-700">Action</label>
          <select
            name="action"
            value={formData.action}
            onChange={handleChange}
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 border p-2"
          >
            <option value="buy">Buy</option>
            <option value="sell">Sell</option>
          </select>
        </div>

        {/* Trade Type */}
        <div>
          <label className="block text-sm font-medium text-gray-700">Trade Type</label>
          <select
            name="trade_type"
            value={formData.trade_type}
            onChange={handleChange}
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 border p-2"
          >
            <option value="intraday">Intraday</option>
            <option value="holding">Holding</option>
            <option value="fo">F&O</option>
            <option value="mf">MF</option>
          </select>
        </div>

        {/* Quantity */}
        <div>
          <label className="block text-sm font-medium text-gray-700">Quantity</label>
          <input
            type="number"
            name="quantity"
            value={formData.quantity}
            onChange={handleChange}
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 border p-2"
            required
            min="1"
          />
        </div>

        {/* Buy Price */}
        <div>
          <label className="block text-sm font-medium text-gray-700">Buy Price</label>
          <input
            type="number"
            name="buy_price"
            value={formData.buy_price}
            onChange={handleChange}
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 border p-2"
            required
            step="0.01"
          />
        </div>

        {/* Sell Price (optional) */}
        {formData.action === 'sell' && (
          <div>
            <label className="block text-sm font-medium text-gray-700">Sell Price</label>
            <input
              type="number"
              name="sell_price"
              value={formData.sell_price}
              onChange={handleChange}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 border p-2"
              step="0.01"
            />
          </div>
        )}
      </div>

      <button
        type="submit"
        disabled={loading}
        className="mt-6 w-full bg-indigo-600 text-white py-3 rounded-lg font-semibold hover:bg-indigo-700 disabled:opacity-50"
      >
        {loading ? 'Adding Trade...' : 'Add Trade'}
      </button>
    </form>
  );
};
