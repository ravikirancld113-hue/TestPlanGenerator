import React, { useState, useEffect } from 'react';
import './index.css';

const API_BASE = 'http://localhost:8000/api';

function App() {
  const [theme, setTheme] = useState(localStorage.getItem('appTheme') || 'light');
  const [currentStep, setCurrentStep] = useState(1);
  const [highestStep, setHighestStep] = useState(1);

  // LLM State
  const [llmProvider, setLlmProvider] = useState(localStorage.getItem('llmProvider') || 'Ollama');
  const [llmUrl, setLlmUrl] = useState(localStorage.getItem('llmUrl') || 'http://localhost:11434');
  const [llmToken, setLlmToken] = useState(localStorage.getItem('llmToken') || '');
  const [llmModel, setLlmModel] = useState(localStorage.getItem('llmModel') || 'gemma3:1b');
  const [llmStatus, setLlmStatus] = useState(null);

  // ALM State
  const [almType, setAlmType] = useState(localStorage.getItem('almType') || 'Jira');
  const [almUrl, setAlmUrl] = useState(localStorage.getItem('almUrl') || '');
  const [almEmail, setAlmEmail] = useState(localStorage.getItem('almEmail') || '');
  const [almToken, setAlmToken] = useState(localStorage.getItem('almToken') || '');
  const [almStatus, setAlmStatus] = useState(null);

  // Payload State
  const [ticketId, setTicketId] = useState('');
  const DEFAULT_OUTPUT_PATH = 'D:\\Ravi\\AITesterBlueprint2x\\AI_Agents\\Test_Planner_Agent\\Generated_Test_Plan.docx';
  const savedPath = localStorage.getItem('templatePath') || '';
  const [templatePath, setTemplatePath] = useState(savedPath.toLowerCase().endsWith('.docx') ? savedPath : DEFAULT_OUTPUT_PATH);
  const [additionalContext, setAdditionalContext] = useState('');
  const [genStatus, setGenStatus] = useState(null);
  
  // Display States
  const [previewData, setPreviewData] = useState(null);
  const [showPreview, setShowPreview] = useState(false);
  const [generatedFilePath, setGeneratedFilePath] = useState(null);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('appTheme', theme);
  }, [theme]);

  // Persist Connections
  useEffect(() => {
    localStorage.setItem('llmProvider', llmProvider);
    localStorage.setItem('llmUrl', llmUrl);
    localStorage.setItem('llmToken', llmToken);
    localStorage.setItem('llmModel', llmModel);
    localStorage.setItem('almType', almType);
    localStorage.setItem('almUrl', almUrl);
    localStorage.setItem('almEmail', almEmail);
    localStorage.setItem('almToken', almToken);
    localStorage.setItem('templatePath', templatePath);
  }, [llmProvider, llmUrl, llmToken, llmModel, almType, almUrl, almEmail, almToken, templatePath]);

  const toggleTheme = () => {
    setTheme(prev => prev === 'dark' ? 'light' : 'dark');
  };

  const advanceStep = (step) => {
    if (step > highestStep) setHighestStep(step);
    setCurrentStep(step);
  };

  const testLlm = async () => {
    setLlmStatus({ type: 'loading', message: 'Testing LLM connection...' });
    try {
      const res = await fetch(`${API_BASE}/test-llm`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ provider: llmProvider, url: llmUrl, token: llmToken })
      });
      const data = await res.json();
      if (data.status === 'success') {
        setLlmStatus({ type: 'success', message: data.message });
      } else {
        setLlmStatus({ type: 'error', message: data.message || 'Connection failed' });
      }
    } catch (err) {
      setLlmStatus({ type: 'error', message: err.message });
    }
  };

  const testAlm = async () => {
    setAlmStatus({ type: 'loading', message: 'Testing ALM connection...' });
    try {
      const res = await fetch(`${API_BASE}/test-alm`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ provider: almType, url: almUrl, email: almEmail, token: almToken })
      });
      const data = await res.json();
      if (data.status === 'success') {
        setAlmStatus({ type: 'success', message: data.message });
      } else {
        setAlmStatus({ type: 'error', message: data.message || 'Connection failed' });
      }
    } catch (err) {
      setAlmStatus({ type: 'error', message: err.message });
    }
  };

  const generatePlan = async () => {
    setGenStatus({ type: 'loading', message: 'Fetching ALM Data & Generating Test Plan...' });
    try {
      const res = await fetch(`${API_BASE}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ticketId,
          almProvider: almType, almUrl, almEmail, almToken,
          llmProvider, llmUrl, llmToken, llmModel,
          templatePath, additionalContext
        })
      });
      const data = await res.json();
      if (res.ok && data.status === 'success') {
        setGenStatus({ type: 'success', message: `✅ Success! Test Plan Generated: ${data.file}` });
        setGeneratedFilePath(data.file);
      } else {
        setGenStatus({ type: 'error', message: data.detail || data.message || 'Generation failed' });
      }
    } catch (err) {
      setGenStatus({ type: 'error', message: err.message });
    }
  };

  const previewFile = async () => {
    if (!generatedFilePath) return;
    setGenStatus({ type: 'loading', message: 'Reading generated document...' });
    try {
      const res = await fetch(`${API_BASE}/preview-file`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filePath: generatedFilePath })
      });
      const data = await res.json();
      if (data.status === 'success') {
        setPreviewData(data.data);
        setShowPreview(true);
        setGenStatus({ type: 'success', message: '✅ Document loaded for preview' });
      } else {
        setGenStatus({ type: 'error', message: data.message });
      }
    } catch (err) {
      setGenStatus({ type: 'error', message: 'Read Error: ' + err.message });
    }
  };

  const attachToJira = async () => {
    if (!generatedFilePath) return;
    try {
      setGenStatus({ type: 'info', message: '📎 Attaching to Jira...' });
      const res = await fetch(`${API_BASE}/attach-jira`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ticketId, almUrl, almEmail, almToken,
          filePath: generatedFilePath
        })
      });
      const data = await res.json();
      if (res.ok && data.status === 'success') {
        setGenStatus({ type: 'success', message: '✅ ' + data.message });
      } else {
        setGenStatus({ type: 'error', message: data.message || 'Upload failed' });
      }
    } catch (e) {
      setGenStatus({ type: 'error', message: 'Connection Error: ' + e.message });
    }
  };

  const renderStepContent = () => {
    switch(currentStep) {
      case 1:
        return (
          <section className="glass-panel">
            <h2>🧠 Step 1: LLM Connection</h2>
            <div className="form-group">
              <label>Choose Provider</label>
              <select className="form-control" value={llmProvider} onChange={(e) => setLlmProvider(e.target.value)}>
                <option value="Ollama">Ollama (Local Models)</option>
                <option value="GROQ">GROQ (Cloud Models)</option>
              </select>
            </div>
            <div className="form-group">
                <label>{llmProvider === 'Ollama' ? 'Ollama URL' : 'GROQ API Key'}</label>
                <input type={llmProvider === 'Ollama' ? 'text' : 'password'} className="form-control" value={llmProvider === 'Ollama' ? llmUrl : llmToken} onChange={(e) => llmProvider === 'Ollama' ? setLlmUrl(e.target.value) : setLlmToken(e.target.value)} />
            </div>
            <div className="form-group">
              <label>Model Execution Name</label>
              <input type="text" className="form-control" value={llmModel} onChange={(e) => setLlmModel(e.target.value)} />
            </div>
            {llmStatus && <div className={`status-indicator status-${llmStatus.type}`}>{llmStatus.message}</div>}
            <div className="btn-row">
              <button className="btn btn-outline" onClick={testLlm}>Test Connection</button>
              <button className="btn btn-primary" disabled={llmStatus?.type !== 'success'} onClick={() => advanceStep(2)}>Next Step ➡️</button>
            </div>
          </section>
        );
      case 2:
        return (
          <section className="glass-panel">
            <h2>🔗 Step 2: JIRA Connection</h2>
            <div className="form-group">
              <label>Jira Environment URL</label>
              <input type="url" className="form-control" value={almUrl} onChange={(e) => setAlmUrl(e.target.value)} />
            </div>
            <div className="form-group">
              <label>Email ID</label>
              <input type="text" className="form-control" value={almEmail} onChange={(e) => setAlmEmail(e.target.value)} />
            </div>
            <div className="form-group">
              <label>Personal Access Token (PAT)</label>
              <input type="password" className="form-control" value={almToken} onChange={(e) => setAlmToken(e.target.value)} />
            </div>
            {almStatus && <div className={`status-indicator status-${almStatus.type}`}>{almStatus.message}</div>}
            <div className="btn-row">
              <button className="btn btn-outline" onClick={testAlm}>Test Connection</button>
              <button className="btn btn-primary" disabled={almStatus?.type !== 'success'} onClick={() => advanceStep(3)}>Next Step ➡️</button>
            </div>
          </section>
        );
      case 3:
        return (
          <section className="glass-panel">
            <h2>🎯 Step 3: Scope Test Parameters</h2>
            <div className="form-group">
              <label>Jira Ticket ID</label>
              <input type="text" className="form-control" value={ticketId} onChange={(e) => setTicketId(e.target.value)} />
            </div>
            <div className="form-group">
              <label>Output Path (Absolute .docx file path)</label>
              <input type="text" className="form-control" value={templatePath} onChange={(e) => setTemplatePath(e.target.value)} />
            </div>
            <div className="btn-row">
              <button className="btn btn-primary" disabled={!ticketId} onClick={() => advanceStep(4)}>Proceed to Generate ➡️</button>
            </div>
          </section>
        );
      case 4:
        return (
          <section className="glass-panel">
            <h2>⚡ Step 4: Generate Test Plan</h2>
            <button className="btn btn-primary" style={{ width: '100%', padding: '15px' }} onClick={generatePlan} disabled={genStatus?.type === 'loading'}>
              🚀 Generate Result
            </button>
            {generatedFilePath && (
              <div style={{ display: 'flex', gap: '15px', marginTop: '20px' }}>
                <button className="btn" style={{ flex: 1, border: '1px solid var(--border-color)' }} onClick={previewFile}>👀 Preview</button>
                <button className="btn" style={{ flex: 1, backgroundColor: '#0052cc', color: '#fff' }} onClick={attachToJira}>📎 Attach to JIRA</button>
              </div>
            )}
            {genStatus && <div className={`status-indicator status-${genStatus.type}`} style={{ marginTop: '20px' }}>{genStatus.message}</div>}
          </section>
        );
      default: return null;
    }
  };

  return (
    <div className="layout-container">
      <div className="sidebar">
        <h2>Process Workflow</h2>
        <div className={`step-item ${currentStep === 1 ? 'active' : ''}`} onClick={() => advanceStep(1)}>1. AI Config</div>
        <div className={`step-item ${currentStep === 2 ? 'active' : ''}`} onClick={() => advanceStep(2)}>2. JIRA Config</div>
        <div className={`step-item ${currentStep === 3 ? 'active' : ''}`} onClick={() => advanceStep(3)}>3. Ticket Scope</div>
        <div className={`step-item ${currentStep === 4 ? 'active' : ''}`} onClick={() => advanceStep(4)}>4. Execution</div>
      </div>

      <div className="main-area">
        <header className="topbar">
          <h1>QA Test Planner Agent</h1>
          <button className="theme-toggle" onClick={toggleTheme}>
            {theme === 'dark' ? '☀️ Switch to White Mode' : '🌙 Switch to Dark Mode'}
          </button>
        </header>
        <div className="content-body">{renderStepContent()}</div>
      </div>

      {showPreview && previewData && Array.isArray(previewData) && (
        <div className="modal-overlay" onClick={() => setShowPreview(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>📝 Document Preview: {generatedFilePath.split('\\').pop()}</h2>
              <button className="close-btn" onClick={() => setShowPreview(false)}>✖</button>
            </div>
            <div className="docx-page">
              {previewData.map((item, idx) => (
                <div key={idx} style={{ marginBottom: item.is_heading ? '25px' : '10px' }}>
                  {item.is_heading ? (
                    <h2 style={{ color: '#0052cc', borderBottom: '2px solid #e2e8f0', paddingBottom: '5px' }}>{item.text}</h2>
                  ) : (
                    <p style={{ color: '#334155', lineHeight: '1.6' }}>{item.text}</p>
                  )}
                </div>
              ))}
              <div className="docx-footer">File Path: {generatedFilePath}</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
