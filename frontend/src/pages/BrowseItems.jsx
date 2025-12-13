import { useState, useEffect } from 'react';
import './BrowseItems.css';

function BrowseItems({ type, user }) {
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState('all');
  const [filterColor, setFilterColor] = useState('all');
  const [filterOptions, setFilterOptions] = useState({ types: [], colors: [] });

  useEffect(() => {
    fetchFilterOptions();
    fetchReports();
  }, [type]);

  // Debounce search to avoid too many API calls
  useEffect(() => {
    const timer = setTimeout(() => {
      fetchReports();
    }, 300); // Wait 300ms after user stops typing

    return () => clearTimeout(timer);
  }, [searchTerm, filterType, filterColor]);

  const fetchFilterOptions = async () => {
    try {
      const response = await fetch(`http://localhost:5001/api/reports/filter-options?type=${type}&status=open`);
      const data = await response.json();

      if (response.ok) {
        setFilterOptions(data);
      }
    } catch (err) {
      console.error('Failed to load filter options:', err);
    }
  };

  const fetchReports = async () => {
    try {
      setLoading(true);

      // Build URL with SQL filtering parameters
      const params = new URLSearchParams({
        type: type,
        status: 'open'
      });

      if (searchTerm) {
        params.append('search', searchTerm);
      }
      if (filterType !== 'all') {
        params.append('item_type', filterType);
      }
      if (filterColor !== 'all') {
        params.append('item_color', filterColor);
      }

      const response = await fetch(`http://localhost:5001/api/reports?${params.toString()}`);
      const data = await response.json();

      if (response.ok) {
        setReports(data);
      } else {
        setError('Failed to load reports');
      }
    } catch (err) {
      setError('Failed to connect to server');
    } finally {
      setLoading(false);
    }
  };

  const handleClaim = async (reportId) => {
    if (!window.confirm('Are you sure you want to claim this item?')) {
      return;
    }

    try {
      const response = await fetch('http://localhost:5001/api/matches', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          report_id: reportId,
          reporter_id: reports.find(r => r.report_id === reportId).user_id,
          claimer_id: user.id,
          status: 'pending',
          notes: 'Claimed from browse page'
        })
      });

      if (response.ok) {
        alert('Claim submitted successfully! Check the Matches page to track your claim.');
        fetchReports();
      } else {
        const data = await response.json();
        alert(data.error || 'Failed to submit claim');
      }
    } catch (err) {
      alert('Failed to connect to server');
    }
  };

  if (loading) {
    return <div className="loading">Loading {type} items...</div>;
  }

  return (
    <div className="browse-page">
      <h1>{type === 'lost' ? 'Browse Lost Items' : 'Browse Found Items'}</h1>
      <p className="page-description">
        {type === 'lost'
          ? 'Browse items that have been reported lost on campus. If you found one of these items, you can help reunite it with its owner!'
          : 'Browse items that have been found on campus. If you lost one of these items, you can claim it!'}
      </p>

      {error && <div className="error-message">{error}</div>}

      <div className="filters">
        <input
          type="text"
          placeholder="Search by name, location, or description..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="search-input"
        />

        <select
          value={filterType}
          onChange={(e) => setFilterType(e.target.value)}
          className="filter-select"
        >
          <option value="all">All Types</option>
          {filterOptions.types.map(type => (
            <option key={type} value={type}>{type}</option>
          ))}
        </select>

        <select
          value={filterColor}
          onChange={(e) => setFilterColor(e.target.value)}
          className="filter-select"
        >
          <option value="all">All Colors</option>
          {filterOptions.colors.map(color => (
            <option key={color} value={color}>{color}</option>
          ))}
        </select>

        <button onClick={fetchReports} className="refresh-btn">
          Refresh
        </button>
      </div>

      <div className="results-count">
        Showing {reports.length} {reports.length === 1 ? 'item' : 'items'}
      </div>

      {reports.length === 0 ? (
        <div className="no-results">
          <p>No {type} items found matching your criteria.</p>
        </div>
      ) : (
        <div className="items-grid">
          {reports.map(report => (
            <div key={report.report_id} className="item-card">
              {report.image_url && (
                <div className="item-image">
                  <img
                    src={`http://localhost:5001${report.image_url}`}
                    alt={report.item?.name}
                    onError={(e) => e.target.style.display = 'none'}
                  />
                </div>
              )}
              <div className="item-content">
                <h3>{report.item?.name || 'Unknown Item'}</h3>

                <div className="item-details">
                  {report.item?.type && (
                    <span className="detail-badge type-badge">{report.item.type}</span>
                  )}
                  {report.item?.color && (
                    <span className="detail-badge color-badge">{report.item.color}</span>
                  )}
                </div>

                {report.item?.description && (
                  <p className="item-description">{report.item.description}</p>
                )}

                <div className="item-meta">
                  <div className="meta-item">
                    <strong>Location:</strong> {report.location}
                  </div>
                  <div className="meta-item">
                    <strong>Date:</strong> {new Date(report.date_reported).toLocaleDateString()}
                  </div>
                  <div className="meta-item">
                    <strong>Status:</strong> <span className="status-open">{report.status}</span>
                  </div>
                </div>

                {report.user_id !== user.id && (
                  <button
                    onClick={() => handleClaim(report.report_id)}
                    className="claim-btn"
                  >
                    {type === 'lost' ? 'I Found This!' : 'This is Mine!'}
                  </button>
                )}

                {report.user_id === user.id && (
                  <div className="own-item-notice">
                    Your Report
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default BrowseItems;
