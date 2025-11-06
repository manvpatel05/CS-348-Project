import { useState } from 'react'
import Auth from './components/Auth'
import './App.css'

function App() {
  const [user, setUser] = useState(null)

  const handleLogin = (userData) => {
    setUser(userData)
  }

  const handleLogout = () => {
    setUser(null)
  }

  if (!user) {
    return <Auth onLogin={handleLogin} />
  }

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>Welcome, {user.first_name} {user.last_name}!</h1>
        <button onClick={handleLogout} className="logout-btn">
          Logout
        </button>
      </header>

      <main className="app-main">
        <div className="user-info">
          <h2>Your Profile</h2>
          <p><strong>Name:</strong> {user.first_name} {user.last_name}</p>
          <p><strong>Username:</strong> {user.username}</p>
          <p><strong>Email:</strong> {user.email}</p>
          <p><strong>Account Created:</strong> {new Date(user.created_at).toLocaleDateString()}</p>
        </div>
      </main>
    </div>
  )
}

export default App
