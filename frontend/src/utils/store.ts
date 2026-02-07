import { create } from 'zustand';

interface Trade {
  id: string;
  stock_symbol: string;
  stock_name: string;
  action: 'buy' | 'sell';
  trade_type: 'intraday' | 'holding' | 'fo' | 'mf';
  quantity: number;
  buy_price: number;
  sell_price?: number;
  trade_date: string;
  total_charges: number;
  realized_pnl?: number;
  is_closed: boolean;
}

interface TradeStore {
  trades: Trade[];
  selectedTrade: Trade | null;
  setTrades: (trades: Trade[]) => void;
  addTrade: (trade: Trade) => void;
  selectTrade: (trade: Trade) => void;
  clearSelected: () => void;
}

export const useTradeStore = create<TradeStore>((set) => ({
  trades: [],
  selectedTrade: null,
  setTrades: (trades) => set({ trades }),
  addTrade: (trade) => set((state) => ({ trades: [trade, ...state.trades] })),
  selectTrade: (trade) => set({ selectedTrade: trade }),
  clearSelected: () => set({ selectedTrade: null }),
}));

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

interface PortfolioStore {
  positions: Position[];
  totalInvested: number;
  totalCurrent: number;
  totalUnrealizedPnL: number;
  setPositions: (positions: Position[]) => void;
  updatePosition: (position: Position) => void;
}

export const usePortfolioStore = create<PortfolioStore>((set) => ({
  positions: [],
  totalInvested: 0,
  totalCurrent: 0,
  totalUnrealizedPnL: 0,
  setPositions: (positions) => {
    const totalInvested = positions.reduce((sum, p) => sum + (p.avg_buy_price * p.quantity), 0);
    const totalCurrent = positions.reduce((sum, p) => sum + (p.current_price * p.quantity), 0);
    const totalUnrealizedPnL = positions.reduce((sum, p) => sum + p.unrealized_pnl, 0);
    
    set({
      positions,
      totalInvested,
      totalCurrent,
      totalUnrealizedPnL,
    });
  },
  updatePosition: (position) => {
    set((state) => ({
      positions: state.positions.map((p) => p.id === position.id ? position : p),
    }));
  },
}));
