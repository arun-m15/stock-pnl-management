'use client';

import React, { useState } from 'react';
import { useApi } from '@/hooks/useApi';

interface NewsItem {
  id: string;
  title: string;
  content: string;
  source: string;
  news_type: string;
  related_symbols: string[];
  impact_level: string;
  published_at: string;
}

export const NewsTickerHorizontal: React.FC = () => {
  const { apiCall } = useApi();
  const [news, setNews] = useState<NewsItem[]>([]);
  const [activeTab, setActiveTab] = useState<'flash' | 'latest' | 'history'>('flash');
  const [autoPlay, setAutoPlay] = useState(true);

  React.useEffect(() => {
    const fetchNews = async () => {
      try {
        const endpoint = activeTab === 'flash' 
          ? '/news/flash' 
          : activeTab === 'latest' 
          ? '/news/latest' 
          : '/news/history';
        
        const response = await apiCall('GET', endpoint);
        setNews(response.news);
      } catch (error) {
        console.error('Failed to fetch news');
      }
    };

    fetchNews();
    const interval = setInterval(fetchNews, 60000); // Refresh every minute
    return () => clearInterval(interval);
  }, [activeTab]);

  const getImpactColor = (level: string) => {
    switch (level) {
      case 'high':
        return 'text-red-600 bg-red-50';
      case 'medium':
        return 'text-yellow-600 bg-yellow-50';
      default:
        return 'text-green-600 bg-green-50';
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-2xl font-bold">Market News</h2>
        <button
          onClick={() => setAutoPlay(!autoPlay)}
          className={`px-4 py-2 rounded ${autoPlay ? 'bg-green-100 text-green-700' : 'bg-gray-100'}`}
        >
          {autoPlay ? 'Auto-playing' : 'Paused'}
        </button>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 mb-4 border-b">
        {(['flash', 'latest', 'history'] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-2 font-semibold border-b-2 ${
              activeTab === tab
                ? 'border-indigo-600 text-indigo-600'
                : 'border-transparent text-gray-600'
            }`}
          >
            {tab.charAt(0).toUpperCase() + tab.slice(1)} News
          </button>
        ))}
      </div>

      {/* News List */}
      <div className="space-y-4 max-h-96 overflow-y-auto">
        {news.map((item) => (
          <div key={item.id} className={`p-4 rounded-lg border ${getImpactColor(item.impact_level)}`}>
            <div className="flex justify-between items-start gap-4">
              <div className="flex-1">
                <h3 className="font-semibold text-sm">{item.title}</h3>
                <p className="text-xs mt-1 opacity-75">{item.content.substring(0, 100)}...</p>
                <div className="mt-2 flex gap-2 flex-wrap">
                  {item.related_symbols?.map((symbol) => (
                    <span key={symbol} className="text-xs bg-white bg-opacity-50 px-2 py-1 rounded">
                      {symbol}
                    </span>
                  ))}
                </div>
              </div>
              <div className="text-xs text-right opacity-75">
                <p>{new Date(item.published_at).toLocaleTimeString()}</p>
                <p>{item.source}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {news.length === 0 && (
        <div className="text-center py-8 text-gray-500">
          No news available for this period
        </div>
      )}
    </div>
  );
};

export const PortfolioRelatedNews: React.FC = () => {
  const { apiCall } = useApi();
  const [news, setNews] = useState<NewsItem[]>([]);
  const [holdings, setHoldings] = useState<any[]>([]);

  React.useEffect(() => {
    const fetchNews = async () => {
      try {
        const response = await apiCall('GET', '/news/portfolio-related');
        setNews(response.news);
        setHoldings(response.holdings);
      } catch (error) {
        console.error('Failed to fetch portfolio news');
      }
    };

    fetchNews();
  }, []);

  return (
    <div className="bg-blue-50 rounded-lg p-6 mt-6">
      <h3 className="text-lg font-bold text-blue-900 mb-4">News About Your Holdings</h3>
      
      <div className="mb-4">
        <p className="text-sm text-blue-800 font-semibold">You're following:</p>
        <div className="flex gap-2 mt-2 flex-wrap">
          {holdings.map((h) => (
            <span key={h.symbol} className="bg-blue-200 text-blue-900 px-3 py-1 rounded-full text-sm font-semibold">
              {h.symbol}
            </span>
          ))}
        </div>
      </div>

      <div className="space-y-2">
        {news.slice(0, 3).map((item) => (
          <div key={item.id} className="bg-white p-3 rounded border-l-4 border-blue-500">
            <p className="font-semibold text-sm">{item.title}</p>
            <p className="text-xs text-gray-600 mt-1">This impacts your holding in {item.related_symbols?.join(', ')}</p>
          </div>
        ))}
      </div>

      {news.length === 0 && (
        <p className="text-sm text-blue-800 italic">No recent news about your holdings</p>
      )}
    </div>
  );
};
