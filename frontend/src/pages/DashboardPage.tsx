import React, { useEffect, useState } from 'react';
import { systemAPI } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Users, FileText, MessageSquare, Activity } from 'lucide-react';
import { AgentStatus } from '../components/AgentStatus';

interface Analytics {
  total_queries: number;
  total_users: number;
  total_documents: number;
  agent_usage: Record<string, number>;
}

export const DashboardPage: React.FC = () => {
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    loadAnalytics();
    const interval = setInterval(loadAnalytics, 60000); // Refresh every minute
    return () => clearInterval(interval);
  }, []);
  
  const loadAnalytics = async () => {
    try {
      const response = await systemAPI.getAnalytics();
      setAnalytics(response.data);
    } catch (error) {
      console.error('Error loading analytics:', error);
    } finally {
      setLoading(false);
    }
  };
  
  const chartData = analytics
    ? Object.entries(analytics.agent_usage).map(([agent, count]) => ({
        name: agent.charAt(0).toUpperCase() + agent.slice(1),
        queries: count,
      }))
    : [];
  
  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Dashboard</h1>
      
      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm">Total Queries</p>
              <p className="text-3xl font-bold text-blue-600">
                {analytics?.total_queries || 0}
              </p>
            </div>
            <MessageSquare className="w-10 h-10 text-blue-500 opacity-20" />
          </div>
        </div>
        
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm">Total Users</p>
              <p className="text-3xl font-bold text-green-600">
                {analytics?.total_users || 0}
              </p>
            </div>
            <Users className="w-10 h-10 text-green-500 opacity-20" />
          </div>
        </div>
        
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm">Documents Indexed</p>
              <p className="text-3xl font-bold text-purple-600">
                {analytics?.total_documents || 0}
              </p>
            </div>
            <FileText className="w-10 h-10 text-purple-500 opacity-20" />
          </div>
        </div>
        
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm">System Status</p>
              <p className="text-3xl font-bold text-green-600">Active</p>
            </div>
            <Activity className="w-10 h-10 text-green-500 opacity-20" />
          </div>
        </div>
      </div>
      
      {/* Agent Usage Chart */}
      <div className="bg-white rounded-lg shadow p-6 mb-8">
        <h2 className="text-lg font-semibold mb-4">Agent Usage</h2>
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="queries" fill="#3b82f6" />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <p className="text-gray-500">No data available yet</p>
        )}
      </div>
      
      {/* Agent Status */}
      <AgentStatus />
    </div>
  );
};
