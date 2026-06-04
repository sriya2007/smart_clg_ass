import React, { useEffect, useState } from 'react';
import { systemAPI } from '../services/api';
import { Activity, Cpu, Database, Zap } from 'lucide-react';

interface AgentStatus {
  agent_name: string;
  description: string;
  status: string;
}

export const AgentStatus: React.FC = () => {
  const [agents, setAgents] = useState<AgentStatus[]>([]);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    loadAgentStatus();
    const interval = setInterval(loadAgentStatus, 30000); // Refresh every 30 seconds
    return () => clearInterval(interval);
  }, []);
  
  const loadAgentStatus = async () => {
    try {
      const response = await systemAPI.getAgentStatus();
      setAgents(response.data.agents || []);
    } catch (error) {
      console.error('Error loading agent status:', error);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
        <Activity className="w-5 h-5 text-blue-500" />
        Agent Status
      </h2>
      
      {loading ? (
        <p className="text-gray-500">Loading agent status...</p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          {agents.map((agent) => (
            <div key={agent.agent_name} className="border border-gray-200 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <h3 className="font-semibold capitalize">{agent.agent_name}</h3>
                <div
                  className={`w-2 h-2 rounded-full ${
                    agent.status === 'active' ? 'bg-green-500' : 'bg-red-500'
                  }`}
                />
              </div>
              <p className="text-xs text-gray-600">{agent.description}</p>
              <p className="text-xs text-gray-500 mt-2">Status: {agent.status}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
