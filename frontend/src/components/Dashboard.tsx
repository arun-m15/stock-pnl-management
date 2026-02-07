'use client';

import React from 'react';

interface DailySummaryProps {
  todayPnL: number;
  chargesPaid: number;
  capitalAtRisk: number;
  tradesCount: number;
  winRatio: number;
}

export const DailySummaryCard: React.FC<DailySummaryProps> = ({
  todayPnL,
  chargesPaid,
  capitalAtRisk,
  tradesCount,
  winRatio,
}) => {
  const isProfitable = todayPnL >= 0;

  return (
    <div className="bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold mb-6">Today's Summary</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Today's P&L */}
        <div className="bg-white bg-opacity-10 rounded-lg p-4">
          <p className="text-sm opacity-80">Today's P&L</p>
          <p className={`text-3xl font-bold ${isProfitable ? 'text-green-400' : 'text-red-400'}`}>
            {isProfitable ? '+' : ''}{todayPnL.toFixed(2)}
          </p>
          <p className="text-xs opacity-70 mt-2">
            {isProfitable ? '✓ Profitable Day' : '✗ Loss'}
          </p>
        </div>

        {/* Charges Paid */}
        <div className="bg-white bg-opacity-10 rounded-lg p-4">
          <p className="text-sm opacity-80">Charges Paid</p>
          <p className="text-3xl font-bold text-orange-300">-{chargesPaid.toFixed(2)}</p>
          <p className="text-xs opacity-70 mt-2">Brokerage + STT + GST</p>
        </div>

        {/* Capital at Risk */}
        <div className="bg-white bg-opacity-10 rounded-lg p-4">
          <p className="text-sm opacity-80">Capital at Risk</p>
          <p className="text-3xl font-bold text-blue-300">{capitalAtRisk.toFixed(2)}</p>
          <p className="text-xs opacity-70 mt-2">In Open Positions</p>
        </div>

        {/* Trade Stats */}
        <div className="bg-white bg-opacity-10 rounded-lg p-4">
          <p className="text-sm opacity-80">Trade Statistics</p>
          <p className="text-3xl font-bold">{tradesCount} trades</p>
          <p className="text-xs opacity-70 mt-2">Win Ratio: {winRatio.toFixed(1)}%</p>
        </div>
      </div>
    </div>
  );
};

interface ChargesExplanationProps {
  breakdown: {
    brokerage: number;
    stt: number;
    exchange_charges: number;
    gst: number;
    stamp_duty: number;
    total_charges: number;
  };
}

export const ChargesExplanation: React.FC<ChargesExplanationProps> = ({ breakdown }) => {
  return (
    <div className="bg-white rounded-lg shadow-lg p-6 mt-6">
      <h3 className="text-lg font-semibold mb-4">Charges Breakdown (Plain English)</h3>

      <div className="space-y-3">
        <div className="flex justify-between items-center pb-3 border-b">
          <div>
            <p className="font-medium">Brokerage</p>
            <p className="text-sm text-gray-600">Commission paid to broker</p>
          </div>
          <p className="font-semibold">₹{breakdown.brokerage.toFixed(2)}</p>
        </div>

        <div className="flex justify-between items-center pb-3 border-b">
          <div>
            <p className="font-medium">Securities Transaction Tax (STT)</p>
            <p className="text-sm text-gray-600">Tax on sale of securities</p>
          </div>
          <p className="font-semibold">₹{breakdown.stt.toFixed(2)}</p>
        </div>

        <div className="flex justify-between items-center pb-3 border-b">
          <div>
            <p className="font-medium">Exchange Charges</p>
            <p className="text-sm text-gray-600">Fee charged by NSE/BSE</p>
          </div>
          <p className="font-semibold">₹{breakdown.exchange_charges.toFixed(2)}</p>
        </div>

        <div className="flex justify-between items-center pb-3 border-b">
          <div>
            <p className="font-medium">GST (18%)</p>
            <p className="text-sm text-gray-600">Goods & Services Tax</p>
          </div>
          <p className="font-semibold">₹{breakdown.gst.toFixed(2)}</p>
        </div>

        <div className="flex justify-between items-center pb-3 border-b">
          <div>
            <p className="font-medium">Stamp Duty</p>
            <p className="text-sm text-gray-600">Government stamp duty</p>
          </div>
          <p className="font-semibold">₹{breakdown.stamp_duty.toFixed(2)}</p>
        </div>

        <div className="flex justify-between items-center pt-3">
          <p className="font-bold text-lg">Total Charges</p>
          <p className="font-bold text-lg text-red-600">₹{breakdown.total_charges.toFixed(2)}</p>
        </div>
      </div>
    </div>
  );
};
