import React from 'react';
import { ChatPage } from './pages/ChatPage';
import { DashboardPage } from './pages/DashboardPage';

interface AppProps {
  page?: 'chat' | 'dashboard';
}

export const App: React.FC<AppProps> = ({ page = 'chat' }) => {
  return page === 'chat' ? <ChatPage /> : <DashboardPage />;
};

export default App;
