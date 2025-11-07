import { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Auth from './components/Auth';
import Layout from './components/Layout';
import BrowseItems from './pages/BrowseItems';
import ReportItem from './pages/ReportItem';
import MyReports from './pages/MyReports';
import Matches from './pages/Matches';
import Account from './pages/Account';
import './App.css';

function App() {
  // Initialize user from localStorage if available
  const [user, setUser] = useState(() => {
    const savedUser = localStorage.getItem('user');
    return savedUser ? JSON.parse(savedUser) : null;
  });

  // Save user to localStorage whenever it changes
  useEffect(() => {
    if (user) {
      localStorage.setItem('user', JSON.stringify(user));
    } else {
      localStorage.removeItem('user');
    }
  }, [user]);

  const handleLogin = (userData) => {
    setUser(userData);
  };

  const handleLogout = () => {
    setUser(null);
  };

  const handleUserUpdate = (updatedUser) => {
    setUser(updatedUser);
  };

  if (!user) {
    return <Auth onLogin={handleLogin} />;
  }

  return (
    <Router>
      <Layout user={user} onLogout={handleLogout}>
        <Routes>
          <Route path="/" element={<BrowseItems type="lost" user={user} />} />
          <Route path="/found" element={<BrowseItems type="found" user={user} />} />
          <Route path="/report" element={<ReportItem user={user} />} />
          <Route path="/my-reports" element={<MyReports user={user} />} />
          <Route path="/matches" element={<Matches user={user} />} />
          <Route path="/account" element={<Account user={user} onUserUpdate={handleUserUpdate} />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;
