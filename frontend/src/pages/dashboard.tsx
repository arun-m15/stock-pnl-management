'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/utils/auth-store';
import { useApi } from '@/hooks/useApi';
import { TradeEntryForm } from '@/components/TradeForm';
import { DailySummaryCard } from '@/components/Dashboard';
import { NewsTickerHorizontal } from '@/components/NewsSection';
import { PnLChart } from '@/components/Charts';

export default function Dashboard() {
  const router = useRouter();
  const { user, token } = useAuthStore();
  const { apiCall, loading, error } = useApi();
  
  const [dailyPnL, setDailyPnL] = useState({
    realized_pnl: 0,
    unrealized_pnl: 0,
    total_pnl: 0,
    total_charges: 0,
    capital_at_risk: 0,
    trades_count: 0,
    winning_trades: 0,
    losing_trades: 0,
    win_ratio: 0,
  });

  useEffect(() => {
    if (!token) {
      router.push('/login');
      return;
    }

    const fetchData = async () => {
      try {
        const response = await apiCall('GET', '/pnl/today');
        setDailyPnL(response);
      } catch (err) {
        console.error('Failed to fetch P&L');
      }
    };

    fetchData();
  }, [token, router]);

  if (!user || !token) {
    return <div>Loading...</div>;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <div className="flex justify-between items-center">
            <h1 className="text-3xl font-bold text-gray-900">Trader's Daily Companion</h1>
            <div className="text-right">
              <p className="text-gray-600">Welcome, {user.full_name}</p>
              <button
                onClick={() => {
                  useAuthStore.getState().logout();
                  router.push('/login');
                }}
                className="text-sm text-indigo-600 hover:text-indigo-900 mt-2"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Daily Summary */}
        <DailySummaryCard
          todayPnL={dailyPnL.total_pnl}
          chargesPaid={dailyPnL.total_charges}
          capitalAtRisk={dailyPnL.capital_at_risk}
          tradesCount={dailyPnL.trades_count}
          winRatio={dailyPnL.win_ratio}
        />

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mt-8">
          {/* Left: Trade Entry & News */}
          <div className="lg:col-span-2 space-y-8">
            <TradeEntryForm />
            <NewsTickerHorizontal />
          </div>

          {/* Right: Quick Stats */}
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold mb-4">Quick Stats</h3>
              <div className="space-y-4">
                <div className="border-b pb-3">
                  <p className="text-sm text-gray-600">Realized P&L</p>
                  <p className={`text-2xl font-bold ${dailyPnL.realized_pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                    ₹{dailyPnL.realized_pnl.toFixed(2)}
                  </p>
                </div>
                <div className="border-b pb-3">
                  <p className="text-sm text-gray-600">Unrealized P&L</p>
                  <p className={`text-2xl font-bold ${dailyPnL.unrealized_pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                    ₹{dailyPnL.unrealized_pnl.toFixed(2)}
                  </p>
                </div>
                <div className="border-b pb-3">
                  <p className="text-sm text-gray-600">Win Ratio</p>
                  <p className="text-2xl font-bold text-blue-600">{dailyPnL.win_ratio.toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Trades Today</p>
                  <p className="text-2xl font-bold">{dailyPnL.trades_count}</p>
                </div>
              </div>
            </div>

            {/* Navigation */}
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold mb-4">Navigate</h3>
              <div className="space-y-2">
                <a href="/portfolio" className="block text-indigo-600 hover:text-indigo-900 font-medium">
                  → Portfolio & Positions
                </a>
                <a href="/analytics" className="block text-indigo-600 hover:text-indigo-900 font-medium">
                  → Trading Analytics
                </a>
                <a href="/journal" className="block text-indigo-600 hover:text-indigo-900 font-medium">
                  → Trade Journal
                </a>
                <a href="/risk" className="block text-indigo-600 hover:text-indigo-900 font-medium">
                  → Risk Dashboard
                </a>
                <a href="/statements" className="block text-indigo-600 hover:text-indigo-900 font-medium">
                  → Upload Statement
                </a>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
