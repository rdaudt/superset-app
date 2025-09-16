import React, { useState, useRef } from 'react';
import axios from 'axios';
import './App.css';

interface ChatMessage {
  id: number;
  type: 'user' | 'system';
  content: string;
  timestamp: Date;
}

interface DashboardData {
  dashboard_id: number;
  embed_url: string;
  config: any;
}

interface GenerationStatus {
  step: string;
  message: string;
  completed: boolean;
}

function App() {
  const [requirements, setRequirements] = useState('');
  const [chatHistory, setChatHistory] = useState<ChatMessage[]>([]);
  const [refinementInput, setRefinementInput] = useState('');
  const [currentDashboard, setCurrentDashboard] = useState<DashboardData | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [isRefining, setIsRefining] = useState(false);
  const [generationStatus, setGenerationStatus] = useState<GenerationStatus | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const API_BASE_URL = 'http://localhost:5000/api';

  const addChatMessage = (type: 'user' | 'system', content: string) => {
    const newMessage: ChatMessage = {
      id: Date.now(),
      type,
      content,
      timestamp: new Date()
    };
    setChatHistory(prev => [...prev, newMessage]);
  };

  const updateGenerationStatus = (step: string, message: string, completed: boolean = false) => {
    setGenerationStatus({ step, message, completed });
  };

  const handleGenerateDashboard = async () => {
    if (!requirements.trim()) {
      alert('Please enter some requirements for your dashboard');
      return;
    }

    setIsGenerating(true);
    setGenerationStatus(null);
    addChatMessage('user', requirements);

    try {
      updateGenerationStatus('analyze', 'Analyzing requirements with LLM...');
      
      const response = await axios.post(`${API_BASE_URL}/generate-dashboard`, {
        requirements: requirements,
        files: [] // TODO: Handle file uploads
      });

      if (response.data.success) {
        updateGenerationStatus('render', 'Dashboard generated successfully!', true);
        setCurrentDashboard(response.data);
        addChatMessage('system', `Dashboard "${response.data.config.dashboard_title}" generated successfully!`);
        setTimeout(() => setGenerationStatus(null), 3000); // Clear status after 3 seconds
      } else {
        updateGenerationStatus('error', `Error: ${response.data.error}`, true);
        addChatMessage('system', `Error: ${response.data.error}`);
        setTimeout(() => setGenerationStatus(null), 5000);
      }
    } catch (error: any) {
      console.error('Error generating dashboard:', error);
      const errorMessage = error.response?.data?.error || error.message;
      updateGenerationStatus('error', `Error: ${errorMessage}`, true);
      addChatMessage('system', `Error generating dashboard: ${errorMessage}`);
      setTimeout(() => setGenerationStatus(null), 5000);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleRefineDashboard = async () => {
    if (!refinementInput.trim() || !currentDashboard) {
      return;
    }

    setIsRefining(true);
    addChatMessage('user', refinementInput);
    addChatMessage('system', 'Refining dashboard...');

    try {
      const response = await axios.post(`${API_BASE_URL}/refine-dashboard`, {
        dashboard_id: currentDashboard.dashboard_id,
        request: refinementInput,
        current_config: currentDashboard.config
      });

      if (response.data.success) {
        // Update the dashboard URL to force refresh
        const updatedDashboard = {
          ...currentDashboard,
          embed_url: currentDashboard.embed_url + '&t=' + Date.now(),
          config: response.data.updated_config
        };
        setCurrentDashboard(updatedDashboard);
        addChatMessage('system', 'Dashboard updated successfully!');
        setRefinementInput('');
      } else {
        addChatMessage('system', `Error: ${response.data.error}`);
      }
    } catch (error: any) {
      console.error('Error refining dashboard:', error);
      addChatMessage('system', `Error refining dashboard: ${error.response?.data?.error || error.message}`);
    } finally {
      setIsRefining(false);
    }
  };

  const handleExportDashboard = async () => {
    if (!currentDashboard) return;

    try {
      const response = await axios.get(`${API_BASE_URL}/export-dashboard/${currentDashboard.dashboard_id}`);
      const blob = new Blob([JSON.stringify(response.data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `dashboard_${currentDashboard.dashboard_id}.json`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Error exporting dashboard:', error);
    }
  };

  const fillExample = (exampleText: string) => {
    setRequirements(exampleText);
  };

  const examples = [
    "Create a comprehensive sales performance dashboard showing monthly revenue trends by region, with interactive filters for product category, sales representative, and date range. Include key metrics like total revenue, conversion rate, and average deal size. Add a top 10 customers table and a regional breakdown chart.",
    
    "Build a marketing analytics dashboard displaying campaign performance with ROI analysis, lead conversion funnels, and channel attribution. Show monthly trends for website traffic, email open rates, and social media engagement. Include filters for campaign type, date range, and marketing channel.",
    
    "Design a customer analytics dashboard with retention analysis, customer segmentation, and lifetime value calculations. Display churn rate trends, customer acquisition costs, and satisfaction scores. Add filters for customer segment, acquisition channel, and time period.",
    
    "Create an e-commerce dashboard showing product performance, inventory levels, and cart abandonment rates. Include sales trends by category, top-selling products, and geographic distribution of orders. Add filters for product category, price range, and fulfillment status."
  ];

  return (
    <div className="app">
      <div className="panel left-panel">
        <div className="panel-header">
          <h1>Dashboard Requirements</h1>
          <p className="subtitle">Describe your analytics dashboard in natural language</p>
        </div>
        
        <div className="input-section">
          <label htmlFor="requirements">What would you like to analyze?</label>
          <textarea 
            id="requirements" 
            value={requirements}
            onChange={(e) => setRequirements(e.target.value)}
            placeholder="Example: Create a sales performance dashboard showing monthly revenue trends by region, with filters for product category and sales rep. Include a top 10 customers table and key metrics like conversion rate..."
          />
        </div>

        <div className="examples">
          <h3>Quick Examples:</h3>
          {examples.map((example, index) => (
            <div 
              key={index}
              className="example" 
              onClick={() => fillExample(example)}
            >
              {`${['📊', '📈', '👥', '🏪'][index]} ${example.substring(0, 60)}...`}
            </div>
          ))}
        </div>

        <div className="file-upload-section">
          <label htmlFor="fileUpload">Upload requirements or data files (optional):</label>
          <input 
            ref={fileInputRef}
            type="file" 
            id="fileUpload" 
            multiple 
            accept=".txt,.md,.csv"
          />
        </div>

        {generationStatus && (
          <div className="status-indicator">
            <div className="status-content">
              <div className={`status-icon ${generationStatus.completed ? 'completed' : 'loading'}`}>
                {generationStatus.completed ? '✓' : '⟳'}
              </div>
              <div className="status-text">
                <div className="status-step">{generationStatus.step.toUpperCase()}</div>
                <div className="status-message">{generationStatus.message}</div>
              </div>
            </div>
          </div>
        )}

        <button 
          className="generate-btn" 
          onClick={handleGenerateDashboard}
          disabled={isGenerating}
        >
          {isGenerating ? 'Generating Dashboard...' : 'Generate Dashboard'}
        </button>

        {chatHistory.length > 0 && (
          <div className="chat-section">
            <h3>Conversation History</h3>
            <div className="chat-history">
              {chatHistory.map((message) => (
                <div key={message.id} className={`chat-message ${message.type}`}>
                  <div className="message-content">{message.content}</div>
                  <div className="message-time">
                    {message.timestamp.toLocaleTimeString()}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {currentDashboard && (
          <div className="refinement-section">
            <label htmlFor="refinementInput">Request changes:</label>
            <div className="refinement-input-group">
              <input 
                type="text" 
                id="refinementInput" 
                value={refinementInput}
                onChange={(e) => setRefinementInput(e.target.value)}
                placeholder="Make the revenue chart bigger, add a filter for sales team..."
                onKeyPress={(e) => e.key === 'Enter' && handleRefineDashboard()}
              />
              <button 
                onClick={handleRefineDashboard}
                disabled={isRefining}
                className="refine-btn"
              >
                {isRefining ? 'Updating...' : 'Update'}
              </button>
            </div>
          </div>
        )}
      </div>
      
      <div className="panel right-panel">
        <div className="dashboard-container">
          {!currentDashboard ? (
            <div className="placeholder-state">
              <div className="placeholder-icon">📊</div>
              <p>Your generated dashboard will appear here</p>
              <p className="placeholder-subtitle">Enter requirements and click "Generate Dashboard"</p>
            </div>
          ) : (
            <>
              <div className="dashboard-header">
                <h2>{currentDashboard.config.dashboard_title}</h2>
                <button 
                  className="export-btn"
                  onClick={handleExportDashboard}
                >
                  Export Superset JSON
                </button>
              </div>
              <iframe 
                src={currentDashboard.embed_url}
                width="100%" 
                height="calc(100% - 60px)"
                frameBorder="0"
                title="Superset Dashboard"
              />
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;