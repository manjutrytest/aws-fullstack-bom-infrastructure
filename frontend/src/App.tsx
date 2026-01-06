import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

interface ApiStatus {
  status: string;
  environment: string;
  timestamp: string;
  version: string;
}

interface HealthCheck {
  database: boolean;
  cache: boolean;
  storage: boolean;
}

function App() {
  const [apiStatus, setApiStatus] = useState<ApiStatus | null>(null);
  const [healthCheck, setHealthCheck] = useState<HealthCheck | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const environment = process.env.REACT_APP_ENVIRONMENT || 'development';
  const apiUrl = process.env.REACT_APP_API_URL || '/api';

  useEffect(() => {
    fetchApiStatus();
    fetchHealthCheck();
  }, []);

  const fetchApiStatus = async () => {
    try {
      const response = await axios.get(`${apiUrl}/status`);
      setApiStatus(response.data);
    } catch (err) {
      console.error('Failed to fetch API status:', err);
      setError('Failed to connect to API');
    }
  };

  const fetchHealthCheck = async () => {
    try {
      const response = await axios.get(`${apiUrl}/health`);
      setHealthCheck(response.data);
    } catch (err) {
      console.error('Failed to fetch health check:', err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: boolean | string) => {
    if (typeof status === 'boolean') {
      return status ? '#4CAF50' : '#f44336';
    }
    return status === 'healthy' ? '#4CAF50' : '#f44336';
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🚀 Fullstack BOM Application</h1>
        <p>Infrastructure deployed via Bill of Materials (BOM)</p>
        
        <div className="status-container">
          <div className="status-card">
            <h2>🌐 Frontend Status</h2>
            <div className="status-item">
              <span>Environment:</span>
              <span className="status-value environment">{environment}</span>
            </div>
            <div className="status-item">
              <span>Deployment:</span>
              <span className="status-value" style={{ color: '#4CAF50' }}>Active</span>
            </div>
            <div className="status-item">
              <span>CDN:</span>
              <span className="status-value" style={{ color: '#4CAF50' }}>CloudFront</span>
            </div>
          </div>

          <div className="status-card">
            <h2>⚙️ Backend API</h2>
            {loading ? (
              <div className="loading">Loading...</div>
            ) : error ? (
              <div className="error">{error}</div>
            ) : apiStatus ? (
              <>
                <div className="status-item">
                  <span>Status:</span>
                  <span 
                    className="status-value" 
                    style={{ color: getStatusColor(apiStatus.status) }}
                  >
                    {apiStatus.status}
                  </span>
                </div>
                <div className="status-item">
                  <span>Environment:</span>
                  <span className="status-value">{apiStatus.environment}</span>
                </div>
                <div className="status-item">
                  <span>Version:</span>
                  <span className="status-value">{apiStatus.version}</span>
                </div>
                <div className="status-item">
                  <span>Last Updated:</span>
                  <span className="status-value">
                    {new Date(apiStatus.timestamp).toLocaleString()}
                  </span>
                </div>
              </>
            ) : (
              <div className="error">API not available</div>
            )}
          </div>

          {healthCheck && (
            <div className="status-card">
              <h2>🏥 Health Check</h2>
              <div className="status-item">
                <span>Database:</span>
                <span 
                  className="status-value" 
                  style={{ color: getStatusColor(healthCheck.database) }}
                >
                  {healthCheck.database ? 'Connected' : 'Disconnected'}
                </span>
              </div>
              <div className="status-item">
                <span>Cache:</span>
                <span 
                  className="status-value" 
                  style={{ color: getStatusColor(healthCheck.cache) }}
                >
                  {healthCheck.cache ? 'Connected' : 'Disconnected'}
                </span>
              </div>
              <div className="status-item">
                <span>Storage:</span>
                <span 
                  className="status-value" 
                  style={{ color: getStatusColor(healthCheck.storage) }}
                >
                  {healthCheck.storage ? 'Available' : 'Unavailable'}
                </span>
              </div>
            </div>
          )}
        </div>

        <div className="architecture-info">
          <h2>🏗️ Architecture Overview</h2>
          <div className="architecture-grid">
            <div className="arch-component">
              <h3>Frontend</h3>
              <ul>
                <li>React TypeScript</li>
                <li>S3 Static Hosting</li>
                <li>CloudFront CDN</li>
                <li>Route53 DNS</li>
              </ul>
            </div>
            <div className="arch-component">
              <h3>Backend</h3>
              <ul>
                <li>EC2 API Servers</li>
                <li>Application Load Balancer</li>
                <li>Auto Scaling Group</li>
                <li>VPC Private Subnets</li>
              </ul>
            </div>
            <div className="arch-component">
              <h3>Data Layer</h3>
              <ul>
                <li>RDS PostgreSQL</li>
                <li>ElastiCache Redis</li>
                <li>S3 Object Storage</li>
                <li>Multi-AZ Deployment</li>
              </ul>
            </div>
            <div className="arch-component">
              <h3>DevOps</h3>
              <ul>
                <li>GitHub Actions CI/CD</li>
                <li>CodeBuild & CodePipeline</li>
                <li>CloudFormation IaC</li>
                <li>BOM-Driven Deployment</li>
              </ul>
            </div>
          </div>
        </div>

        <div className="actions">
          <button onClick={fetchApiStatus} className="refresh-btn">
            🔄 Refresh API Status
          </button>
          <button onClick={fetchHealthCheck} className="refresh-btn">
            🏥 Check Health
          </button>
        </div>

        <footer className="app-footer">
          <p>
            Deployed with ❤️ using BOM-driven infrastructure
          </p>
          <p>
            <a 
              href="https://github.com/your-org/aws-fullstack-bom-infrastructure" 
              target="_blank" 
              rel="noopener noreferrer"
            >
              View Source Code
            </a>
          </p>
        </footer>
      </header>
    </div>
  );
}

export default App;