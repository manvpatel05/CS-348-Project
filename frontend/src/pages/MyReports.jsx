import { useState, useEffect } from 'react';
import './MyReports.css';

function MyReports({ user }) {
    const [reports, setReports] = useState([]);
    const [analytics, setAnalytics] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [filter, setFilter] = useState('all');

    useEffect(() => {
        fetchMyReports();
        fetchAnalytics();
    }, [user.id]);

    const fetchAnalytics = async () => {
        try {
            const response = await fetch(`http://localhost:5001/api/analytics/user/${user.id}`);
            const data = await response.json();

            if (response.ok) {
                setAnalytics(data);
            }
        } catch (err) {
            console.error('Failed to load analytics:', err);
        }
    };

    const fetchMyReports = async () => {
        try {
            setLoading(true);
            const response = await fetch(`http://localhost:5001/api/reports?user_id=${user.id}`);
            const data = await response.json();

            if (response.ok) {
                setReports(data);
            } else {
                setError('Failed to load your reports');
            }
        } catch (err) {
            setError('Failed to connect to server');
        } finally {
            setLoading(false);
        }
    };

    const handleDelete = async (reportId) => {
        if (!window.confirm('Are you sure you want to delete this report?')) {
            return;
        }

        try {
            const response = await fetch(`http://localhost:5001/api/reports/${reportId}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                setReports(reports.filter(r => r.report_id !== reportId));
            } else {
                alert('Failed to delete report');
            }
        } catch (err) {
            alert('Failed to connect to server');
        }
    };

    const handleStatusChange = async (reportId, newStatus) => {
        try {
            const response = await fetch(`http://localhost:5001/api/reports/${reportId}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ status: newStatus })
            });

            if (response.ok) {
                const updatedReport = await response.json();
                setReports(reports.map(r =>
                    r.report_id === reportId ? updatedReport : r
                ));
            } else {
                alert('Failed to update status');
            }
        } catch (err) {
            alert('Failed to connect to server');
        }
    };

    const filteredReports = reports.filter(report => {
        if (filter === 'all') return true;
        if (filter === 'lost') return report.report_type === 'lost';
        if (filter === 'found') return report.report_type === 'found';
        return report.status === filter;
    });

    if (loading) {
        return <div className="loading">Loading your reports...</div>;
    }

    return (
        <div className="my-reports-page">
            <h1>My Reports</h1>
            <p className="page-description">
                Manage all your lost and found reports in one place.
            </p>

            {/* Analytics Summary Section */}
            {analytics && (
                <div className="analytics-section">
                    <h2>Report Statistics</h2>

                    {/* Top Row - Key Metrics */}
                    <div className="analytics-grid">
                        <div className="analytics-card">
                            <div className="analytics-icon"></div>
                            <div className="analytics-content">
                                <h3>Total Reports</h3>
                                <div className="analytics-value">{reports.length}</div>
                            </div>
                        </div>

                        <div className="analytics-card">
                            <div className="analytics-icon"></div>
                            <div className="analytics-content">
                                <h3>Lost Items</h3>
                                <div className="analytics-value">
                                    {analytics.by_type.find(t => t.type === 'lost')?.count || 0}
                                </div>
                            </div>
                        </div>

                        <div className="analytics-card">
                            <div className="analytics-icon"></div>
                            <div className="analytics-content">
                                <h3>Found Items</h3>
                                <div className="analytics-value">
                                    {analytics.by_type.find(t => t.type === 'found')?.count || 0}
                                </div>
                            </div>
                        </div>

                        <div className="analytics-card">
                            <div className="analytics-icon"></div>
                            <div className="analytics-content">
                                <h3>Total Matches</h3>
                                <div className="analytics-value">{analytics.total_matches}</div>
                                <div className="analytics-subtitle">
                                    {analytics.confirmed_matches} confirmed
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Detailed Analytics */}
                    <div className="analytics-details">
                        {/* By Category */}
                        {analytics.by_category.length > 0 && (
                            <div className="analytics-detail-card">
                                <h3>Items by Category</h3>
                                <div className="analytics-list">
                                    {analytics.by_category.map((item, idx) => (
                                        <div key={idx} className="analytics-item">
                                            <span className="analytics-label">{item.category}</span>
                                            <div className="analytics-bar-container">
                                                <div
                                                    className="analytics-bar"
                                                    style={{
                                                        width: `${(item.count / Math.max(...analytics.by_category.map(c => c.count))) * 100}%`
                                                    }}
                                                />
                                            </div>
                                            <span className="analytics-count">{item.count}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* By Location */}
                        {analytics.by_location.length > 0 && (
                            <div className="analytics-detail-card">
                                <h3>Top Locations</h3>
                                <div className="analytics-list">
                                    {analytics.by_location.map((item, idx) => (
                                        <div key={idx} className="analytics-item">
                                            <span className="analytics-label">{item.location}</span>
                                            <div className="analytics-bar-container">
                                                <div
                                                    className="analytics-bar location-bar"
                                                    style={{
                                                        width: `${(item.count / Math.max(...analytics.by_location.map(l => l.count))) * 100}%`
                                                    }}
                                                />
                                            </div>
                                            <span className="analytics-count">{item.count}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* By Status */}
                        {analytics.by_status.length > 0 && (
                            <div className="analytics-detail-card">
                                <h3>Report Status</h3>
                                <div className="analytics-list">
                                    {analytics.by_status.map((item, idx) => (
                                        <div key={idx} className="analytics-item">
                                            <span className="analytics-label capitalize">{item.status}</span>
                                            <div className="analytics-bar-container">
                                                <div
                                                    className="analytics-bar status-bar"
                                                    style={{
                                                        width: `${(item.count / reports.length) * 100}%`
                                                    }}
                                                />
                                            </div>
                                            <span className="analytics-count">{item.count}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* By Color */}
                        {analytics.by_color.length > 0 && (
                            <div className="analytics-detail-card">
                                <h3>Common Colors</h3>
                                <div className="analytics-list">
                                    {analytics.by_color.map((item, idx) => (
                                        <div key={idx} className="analytics-item">
                                            <span className="analytics-label">{item.color}</span>
                                            <div className="analytics-bar-container">
                                                <div
                                                    className="analytics-bar color-bar"
                                                    style={{
                                                        width: `${(item.count / Math.max(...analytics.by_color.map(c => c.count))) * 100}%`
                                                    }}
                                                />
                                            </div>
                                            <span className="analytics-count">{item.count}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            )}

            {error && <div className="error-message">{error}</div>}

            <div className="reports-header">
                <div className="filter-tabs">
                    <button
                        className={filter === 'all' ? 'active' : ''}
                        onClick={() => setFilter('all')}
                    >
                        All ({reports.length})
                    </button>
                    <button
                        className={filter === 'lost' ? 'active' : ''}
                        onClick={() => setFilter('lost')}
                    >
                        Lost ({reports.filter(r => r.report_type === 'lost').length})
                    </button>
                    <button
                        className={filter === 'found' ? 'active' : ''}
                        onClick={() => setFilter('found')}
                    >
                        Found ({reports.filter(r => r.report_type === 'found').length})
                    </button>
                    <button
                        className={filter === 'open' ? 'active' : ''}
                        onClick={() => setFilter('open')}
                    >
                        Open ({reports.filter(r => r.status === 'open').length})
                    </button>
                    <button
                        className={filter === 'matched' ? 'active' : ''}
                        onClick={() => setFilter('matched')}
                    >
                        Matched ({reports.filter(r => r.status === 'matched').length})
                    </button>
                </div>

                <button onClick={fetchMyReports} className="refresh-btn">
                    Refresh
                </button>
            </div>

            {filteredReports.length === 0 ? (
                <div className="no-reports">
                    <h3>No reports found</h3>
                    <p>You haven't created any reports yet. Click "Report Item" to get started!</p>
                </div>
            ) : (
                <div className="reports-list">
                    {filteredReports.map(report => (
                        <div key={report.report_id} className="report-card">
                            {report.image_url && (
                                <div className="report-image">
                                    <img
                                        src={`http://localhost:5001${report.image_url}`}
                                        alt={report.item?.name}
                                        onError={(e) => e.target.style.display = 'none'}
                                    />
                                </div>
                            )}

                            <div className="report-content">
                                <div className="report-header-info">
                                    <h3>{report.item?.name || 'Unknown Item'}</h3>
                                    <span className={`report-type-badge ${report.report_type}`}>
                                        {report.report_type}
                                    </span>
                                </div>

                                <div className="report-details-grid">
                                    {report.item?.type && (
                                        <div className="detail">
                                            <strong>Category:</strong> {report.item.type}
                                        </div>
                                    )}
                                    {report.item?.color && (
                                        <div className="detail">
                                            <strong>Color:</strong> {report.item.color}
                                        </div>
                                    )}
                                    <div className="detail">
                                        <strong>Location:</strong> {report.location}
                                    </div>
                                    <div className="detail">
                                        <strong>Date:</strong> {new Date(report.date_reported).toLocaleDateString()}
                                    </div>
                                </div>

                                {report.item?.description && (
                                    <p className="report-description">{report.item.description}</p>
                                )}

                                <div className="report-actions">
                                    <select
                                        value={report.status}
                                        onChange={(e) => handleStatusChange(report.report_id, e.target.value)}
                                        className="status-select"
                                    >
                                        <option value="open">Open</option>
                                        <option value="matched">Matched</option>
                                        <option value="closed">Closed</option>
                                    </select>

                                    <button
                                        onClick={() => handleDelete(report.report_id)}
                                        className="delete-btn"
                                    >
                                        Delete
                                    </button>
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}

export default MyReports;
