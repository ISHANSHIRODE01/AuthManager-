import { useState } from 'react'
import './App.css'

function App() {
  const [loading, setLoading] = useState(false)
  const [logs, setLogs] = useState([])
  const [processedCount, setProcessedCount] = useState(0)
  const [tableData, setTableData] = useState([])

  const addLog = (msg, type = 'info') => {
    const time = new Date().toLocaleTimeString()
    setLogs(prev => [{ time, msg, type }, ...prev])
  }

  const handleSync = async () => {
    setLoading(true)
    setTableData([]) // Clear previous table
    addLog('Starting sync process...', 'info')

    try {
      const response = await fetch('http://localhost:5001/scan-emails')
      const data = await response.json()

      if (response.ok && (data.status === 'success' || data.status === 'warning')) {
        setProcessedCount(prev => prev + data.processed)

        if (data.status === 'success') {
          addLog(`Success! Processed ${data.processed} emails.`, 'success')
          addLog(`Acked ${data.acked} emails from queue.`, 'info')
        } else {
          addLog(`Warning: ${data.message}`, 'info')
        }

        if (data.data && data.data.length > 0) {
          setTableData(data.data)
        }
      } else {
        addLog(`Error: ${data.message || 'Unknown error'}`, 'error')
      }
    } catch (err) {
      addLog(`Network Error: ${err.message}`, 'error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <header>
        <h1>AuthManager</h1>
        <p className="subtitle">Idempotent Gmail Sync Processor</p>
      </header>

      <div className="dashboard">
        {/* Status Card */}
        <div className="card sync-section">
          <div>
            <div className="stat-label">Session Processed</div>
            <div className="stat-value">{processedCount}</div>
          </div>
          <button
            className="primary-btn"
            onClick={handleSync}
            disabled={loading}
          >
            {loading ? 'Syncing...' : 'Sync Now'}
          </button>
        </div>

        {/* Console Log Card */}
        <div className="card logs-container">
          <h2>Activity Log</h2>
          <ul className="log-list">
            {logs.length === 0 && (
              <li className="log-item">
                <span className="log-time">--:--:--</span>
                <span className="log-msg" style={{ opacity: 0.5 }}>Ready to sync...</span>
              </li>
            )}
            {logs.map((log, index) => (
              <li key={index} className="log-item">
                <span className="log-time">{log.time}</span>
                <span className={`log-msg ${log.type}`}>{log.msg}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Data Table Card */}
        {tableData.length > 0 && (
          <div className="card">
            <h2>Processed Data Preview</h2>
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    {tableData[0].map((header, index) => (
                      <th key={index}>{header}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {tableData.slice(1).map((row, rowIndex) => (
                    <tr key={rowIndex}>
                      {row.map((cell, cellIndex) => (
                        <td key={cellIndex} title={cell}>{cell}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default App
