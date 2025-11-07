import { Link, useLocation } from 'react-router-dom';
import './Layout.css';

function Layout({ user, onLogout, children }) {
  const location = useLocation();

  const isActive = (path) => {
    return location.pathname === path ? 'active' : '';
  };

  return (
    <div className="layout">
      <nav className="navbar">
        <div className="navbar-brand">
          <h1>Campus Lost & Found</h1>
        </div>

        <div className="navbar-links">
          <Link to="/" className={isActive('/')}>
            Browse Lost
          </Link>
          <Link to="/found" className={isActive('/found')}>
            Browse Found
          </Link>
          <Link to="/report" className={isActive('/report')}>
            Report Item
          </Link>
          <Link to="/my-reports" className={isActive('/my-reports')}>
            My Reports
          </Link>
          <Link to="/matches" className={isActive('/matches')}>
            Matches
          </Link>
          <Link to="/account" className={isActive('/account')}>
            Account
          </Link>
        </div>

        <div className="navbar-user">
          <span className="user-name">
            {user.first_name} {user.last_name}
          </span>
          <button onClick={onLogout} className="logout-btn">
            Logout
          </button>
        </div>
      </nav>

      <main className="main-content">
        {children}
      </main>
    </div>
  );
}

export default Layout;
