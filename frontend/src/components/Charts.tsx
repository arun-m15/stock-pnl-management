'use client';

import React from 'react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

interface DailyPnL {
  date: string;
  realized: number;
  unrealized: number;
  total: number;
}

interface PnLChartProps {
  data: DailyPnL[];
}

export const PnLChart: React.FC<PnLChartProps> = ({ data }) => {
  return (
    <div className="w-full h-96 bg-white p-4 rounded-lg shadow">
      <h3 className="text-lg font-semibold mb-4">P&L Trend</h3>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="realized" stroke="#10b981" />
          <Line type="monotone" dataKey="unrealized" stroke="#3b82f6" />
          <Line type="monotone" dataKey="total" stroke="#f59e0b" />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

interface PerformerData {
  symbol: string;
  pnl: number;
  pnl_percent: number;
}

interface PerformersChartProps {
  best: PerformerData[];
  worst: PerformerData[];
}

export const PerformersChart: React.FC<PerformersChartProps> = ({ best, worst }) => {
  const data = [
    ...best.map(d => ({ ...d, type: 'Best' })),
    ...worst.map(d => ({ ...d, type: 'Worst' }))
  ];

  return (
    <div className="w-full h-96 bg-white p-4 rounded-lg shadow">
      <h3 className="text-lg font-semibold mb-4">Best & Worst Performers</h3>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="symbol" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey="pnl_percent" fill="#8884d8" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};
