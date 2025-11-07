import { useState, useEffect } from 'react';
import './Matches.css';

function Matches({ user }) {
  const [matches, setMatches] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchMatches();
  }, [user.id]);

  const fetchMatches = async () => {
    try {
      setLoading(true);
      // Fetch matches where user is either reporter or claimer
      const [reporterResponse, claimerResponse] = await Promise.all([
        fetch(`http://localhost:5001/api/matches?reporter_id=${user.id}`),
        fetch(`http://localhost:5001/api/matches?claimer_id=${user.id}`)
      ]);

      const reporterData = await reporterResponse.json();
      const claimerData = await claimerResponse.json();

      if (reporterResponse.ok && claimerResponse.ok) {
        // Combine and deduplicate matches
        const allMatches = [...reporterData, ...claimerData];
        const uniqueMatches = Array.from(
          new Map(allMatches.map(m => [m.match_id, m])).values()
        );
        setMatches(uniqueMatches);
      } else {
        setError('Failed to load matches');
      }
    } catch (err) {
      setError('Failed to connect to server');
    } finally {
      setLoading(false);
    }
  };

  const handleStatusChange = async (matchId, newStatus) => {
    try {
      const response = await fetch(`http://localhost:5001/api/matches/${matchId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ status: newStatus })
      });

      if (response.ok) {
        const updatedMatch = await response.json();
        setMatches(matches.map(m =>
          m.match_id === matchId ? updatedMatch : m
        ));
      } else {
        alert('Failed to update match status');
      }
    } catch (err) {
      alert('Failed to connect to server');
    }
  };

  const handleDelete = async (matchId) => {
    if (!window.confirm('Are you sure you want to delete this match?')) {
      return;
    }

    try {
      const response = await fetch(`http://localhost:5001/api/matches/${matchId}`, {
        method: 'DELETE'
      });

      if (response.ok) {
        setMatches(matches.filter(m => m.match_id !== matchId));
      } else {
        alert('Failed to delete match');
      }
    } catch (err) {
      alert('Failed to connect to server');
    }
  };

  const filteredMatches = matches.filter(match => {
    if (filter === 'all') return true;
    if (filter === 'my-reports') return match.reporter_id === user.id;
    if (filter === 'my-claims') return match.claimer_id === user.id;
    return match.status === filter;
  });

  const isReporter = (match) => match.reporter_id === user.id;

  if (loading) {
    return <div className="loading">Loading matches...</div>;
  }

  return (
    <div className="matches-page">
      <h1>Matches</h1>
      <p className="page-description">
        View and manage matches between lost and found items.
      </p>

      {error && <div className="error-message">{error}</div>}

      <div className="matches-header">
        <div className="filter-tabs">
          <button
            className={filter === 'all' ? 'active' : ''}
            onClick={() => setFilter('all')}
          >
            All ({matches.length})
          </button>
          <button
            className={filter === 'my-reports' ? 'active' : ''}
            onClick={() => setFilter('my-reports')}
          >
            My Reports ({matches.filter(m => m.reporter_id === user.id).length})
          </button>
          <button
            className={filter === 'my-claims' ? 'active' : ''}
            onClick={() => setFilter('my-claims')}
          >
            My Claims ({matches.filter(m => m.claimer_id === user.id).length})
          </button>
          <button
            className={filter === 'pending' ? 'active' : ''}
            onClick={() => setFilter('pending')}
          >
            Pending ({matches.filter(m => m.status === 'pending').length})
          </button>
          <button
            className={filter === 'confirmed' ? 'active' : ''}
            onClick={() => setFilter('confirmed')}
          >
            Confirmed ({matches.filter(m => m.status === 'confirmed').length})
          </button>
        </div>

        <button onClick={fetchMatches} className="refresh-btn">
          Refresh
        </button>
      </div>

      {filteredMatches.length === 0 ? (
        <div className="no-matches">
          <h3>No matches found</h3>
          <p>When someone claims your reported item or you claim an item, it will appear here.</p>
        </div>
      ) : (
        <div className="matches-list">
          {filteredMatches.map(match => (
            <div key={match.match_id} className="match-card">
              <div className="match-header">
                <div className="match-info">
                  <h3>Match #{match.match_id}</h3>
                  <span className={`match-status-badge ${match.status}`}>
                    {match.status}
                  </span>
                </div>
                <div className="match-role">
                  {isReporter(match) ? (
                    <span className="role-badge reporter">You reported this item</span>
                  ) : (
                    <span className="role-badge claimer">You claimed this item</span>
                  )}
                </div>
              </div>

              {/* Item Information */}
              {match.report?.item && (
                <div className="item-info-section">
                  <h4>Item Details</h4>
                  <div className="item-info-grid">
                    <div className="detail-item">
                      <strong>Item:</strong> {match.report.item.name}
                    </div>
                    {match.report.item.type && (
                      <div className="detail-item">
                        <strong>Type:</strong> {match.report.item.type}
                      </div>
                    )}
                    {match.report.item.color && (
                      <div className="detail-item">
                        <strong>Color:</strong> {match.report.item.color}
                      </div>
                    )}
                    <div className="detail-item">
                      <strong>Location:</strong> {match.report.location}
                    </div>
                    <div className="detail-item">
                      <strong>Report Type:</strong> <span className="report-type-badge">{match.report.report_type}</span>
                    </div>
                    <div className="detail-item">
                      <strong>Date:</strong> {new Date(match.report.date_reported).toLocaleDateString()}
                    </div>
                  </div>
                </div>
              )}

              <div className="match-details">
                <div className="detail-item">
                  <strong>Match ID:</strong> #{match.match_id}
                </div>
                <div className="detail-item">
                  <strong>Date Matched:</strong> {new Date(match.date_matched).toLocaleDateString()}
                </div>
              </div>

              {/* Contact Information - Only shown when confirmed */}
              {match.status === 'confirmed' && (
                <div className="contact-info-section">
                  <h4>Contact Information</h4>
                  <p className="contact-notice">This match has been confirmed! You can now contact each other.</p>
                  <div className="contact-grid">
                    <div className="contact-card">
                      <div className="contact-label">Reporter:</div>
                      <div className="contact-name">
                        {match.reporter?.first_name} {match.reporter?.last_name}
                      </div>
                      <div className="contact-username">@{match.reporter?.username}</div>
                      {match.reporter?.email && (
                        <a href={`mailto:${match.reporter.email}`} className="contact-email">
                          {match.reporter.email}
                        </a>
                      )}
                    </div>
                    <div className="contact-card">
                      <div className="contact-label">Claimer:</div>
                      <div className="contact-name">
                        {match.claimer?.first_name} {match.claimer?.last_name}
                      </div>
                      <div className="contact-username">@{match.claimer?.username}</div>
                      {match.claimer?.email && (
                        <a href={`mailto:${match.claimer.email}`} className="contact-email">
                          {match.claimer.email}
                        </a>
                      )}
                    </div>
                  </div>
                </div>
              )}

              {match.notes && (
                <div className="match-notes">
                  <strong>Notes:</strong> {match.notes}
                </div>
              )}

              <div className="match-actions">
                {isReporter(match) && match.status === 'pending' && (
                  <>
                    <button
                      onClick={() => handleStatusChange(match.match_id, 'confirmed')}
                      className="confirm-btn"
                    >
                      Confirm Match
                    </button>
                    <button
                      onClick={() => handleStatusChange(match.match_id, 'rejected')}
                      className="reject-btn"
                    >
                      Reject
                    </button>
                  </>
                )}

                {match.status !== 'pending' && (
                  <div className="match-final-status">
                    Status: <strong>{match.status}</strong>
                  </div>
                )}

                <button
                  onClick={() => handleDelete(match.match_id)}
                  className="delete-btn-small"
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default Matches;
