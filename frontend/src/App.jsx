import { useState } from 'react';
import axios from 'axios';
import './index.css';

function App() {
  const [activeTab, setActiveTab] = useState('register');
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');

  // States
  const [currentUser, setCurrentUser] = useState(null);
  const [trips, setTrips] = useState([]);
  const [myBookings, setMyBookings] = useState([]);
  const [pendingPayment, setPendingPayment] = useState(null);

  // Setup generic Axios instance to point to our proxy
  const api = axios.create({ baseURL: '/api' });

  // 1. User Service (Register / Login)
  const handleRegister = async (e) => {
    e.preventDefault();
    setLoading(true); setMessage('');
    try {
      const res = await api.post('/user/users/', {
        name: e.target.name.value,
        email: e.target.email.value
      });
      setCurrentUser(res.data);
      setMessage(`Welcome ${res.data.name}! Registration successful.`);
      setActiveTab('trips');
    } catch (err) {
      setMessage(err.response?.data?.detail || 'Registration failed.');
    }
    setLoading(false);
  };

  // 2. Trip Service (Search)
  const searchTrips = async (e) => {
    e.preventDefault();
    setLoading(true); setMessage('');
    try {
      const origin = e.target.origin.value;
      const destination = e.target.destination.value;
      const date = e.target.date.value;
      
      const res = await api.get(`/trip/trips/search?origin=${origin}&destination=${destination}&date=${date}`);
      if (res.data.length === 0) {
        setMessage('No trips found for this route.');
      }
      setTrips(res.data);
    } catch (err) {
      setMessage('Failed to connect to Trip Backend.');
    }
    setLoading(false);
  };

  // 3. Booking Service (Book Ticket)
  const bookTrip = async (trip) => {
    if (!currentUser) return alert("Please register/login first!");
    try {
      const res = await api.post('/booking/bookings/', {
        user_id: currentUser.id,
        trip_id: trip.id,
        seat_number: '12A'
      });
      alert(`Booking Confirmed! Reference: ${res.data.id}. (Check your Gmail)`);
      setMyBookings([...myBookings, { ...res.data, trip_details: trip }]);
    } catch (err){
      alert('Booking failed. Is Kafka running?');
    }
  };

  // 4. Payment Execution
  const executePayment = async (e) => {
    e.preventDefault();
    setLoading(true); setMessage('');
    try {
      const res = await api.post(`/payment/process?booking_reference=${pendingPayment.id}&amount=${pendingPayment.trip_details.price}`);
      alert(`Payment Successful! Transaction ID: ${res.data.payment_id}`);
      
      // Update booking status locally
      setMyBookings(prev => prev.map(b => b.id === pendingPayment.id ? { ...b, status: 'PAID' } : b));
      setPendingPayment(null);
      setActiveTab('bookings');
    } catch (err) {
      alert('Payment failed.');
    }
    setLoading(false);
  };

  const startPayment = (booking) => {
    setPendingPayment(booking);
    setActiveTab('payment');
  };

  return (
    <div className="layout">
      {!pendingPayment && (
        <aside className="sidebar">
          <h2>BusApp</h2>
          <nav>
            <button className={activeTab === 'register' ? 'active' : ''} onClick={() => setActiveTab('register')}>
              Auth / User
            </button>
            <button className={activeTab === 'trips' ? 'active' : ''} onClick={() => setActiveTab('trips')}>
              Search Trips
            </button>
            <button className={activeTab === 'bookings' ? 'active' : ''} onClick={() => setActiveTab('bookings')}>
              My Bookings
            </button>
          </nav>
        </aside>
      )}

      <main className={pendingPayment ? "content full-width" : "content"}>
        {!pendingPayment && (
          <header>
            <h1>{activeTab === 'register' ? 'User Profile' : activeTab === 'trips' ? 'Find a Journey' : 'Manage Bookings'}</h1>
            {currentUser && <div className="user-badge">👤 {currentUser.name}</div>}
          </header>
        )}

        {message && <div className="toast-msg">{message}</div>}

        {activeTab === 'register' && !pendingPayment && (
          <section className="card form-container">
            <h3>Create an Account</h3>
            <p>Register via the <strong>User Service</strong> to start booking.</p>
            <form onSubmit={handleRegister}>
              <input type="text" name="name" placeholder="Full Name (e.g. John Doe)" required />
              <input type="email" name="email" placeholder="Email Address" required />
              <button type="submit" disabled={loading}>
                {loading ? 'Processing...' : 'Register User'}
              </button>
            </form>
          </section>
        )}

        {activeTab === 'trips' && !pendingPayment && (
          <div className="trips-section">
            <section className="search-box card">
              <h3>Search (Trip Service)</h3>
              <form onSubmit={searchTrips}>
                <input type="text" name="origin" placeholder="From (e.g. Istanbul)" defaultValue="Istanbul" required />
                <input type="text" name="destination" placeholder="To (e.g. Ankara)" defaultValue="Ankara" required />
                <input type="date" name="date" defaultValue="2026-04-20" required />
                <button type="submit" disabled={loading}>
                  {loading ? 'Searching...' : 'Search Trips'}
                </button>
              </form>
            </section>

            <section className="results">
              {trips.map(trip => (
                <div key={trip.id} className="trip-card">
                  <div className="trip-info">
                    <h3>{trip.origin} ➔ {trip.destination}</h3>
                    <p>Date: {trip.date} • {trip.available_seats} Seats Left</p>
                    <span className="price">${trip.price}</span>
                  </div>
                  <button onClick={() => bookTrip(trip)} className="btn-secondary">Buy Ticket</button>
                </div>
              ))}
            </section>
          </div>
        )}

        {activeTab === 'bookings' && !pendingPayment && (
          <section className="results">
            {myBookings.length === 0 ? (
              <p>You have no bookings yet.</p>
            ) : (
              myBookings.map((b, idx) => (
                <div key={idx} className="trip-card payment-card">
                  <div className="trip-info">
                    <h3>Booking #{b.id}</h3>
                    <p>{b.trip_details.origin} ➔ {b.trip_details.destination}</p>
                    <p>Status: <strong className={b.status === 'PAID' ? 'status-paid' : 'status-conf'}>{b.status}</strong></p>
                  </div>
                  {b.status !== 'PAID' && (
                    <button onClick={() => startPayment(b)} className="btn-pay">Go to Payment</button>
                  )}
                </div>
              ))
            )}
          </section>
        )}

        {activeTab === 'payment' && pendingPayment && (
          <div className="payment-page">
            <button className="back-btn" onClick={() => {setPendingPayment(null); setActiveTab('bookings');}}>← Back to Bookings</button>
            <div className="payment-grid">
              <section className="card payment-form">
                <h2>Secure Checkout</h2>
                <div className="card-visual">
                   <div className="chip"></div>
                   <div className="card-number">#### #### #### ####</div>
                   <div className="card-footer">
                      <span>CARD HOLDER</span>
                      <span>EXPIRES</span>
                   </div>
                </div>
                <form onSubmit={executePayment}>
                  <div className="form-group">
                    <label>Card Number</label>
                    <input type="text" placeholder="0000 0000 0000 0000" REQUIRED />
                  </div>
                  <div className="form-row">
                    <div className="form-group">
                       <label>Expiry Date</label>
                       <input type="text" placeholder="MM/YY" REQUIRED />
                    </div>
                    <div className="form-group">
                       <label>CVV</label>
                       <input type="password" placeholder="***" REQUIRED />
                    </div>
                  </div>
                  <button type="submit" className="pay-now-btn" disabled={loading}>
                    {loading ? 'Processing...' : `Pay $${pendingPayment.trip_details.price}`}
                  </button>
                </form>
              </section>

              <section className="order-summary">
                <div className="card">
                  <h3>Order Summary</h3>
                  <div className="summary-item">
                    <span>Route</span>
                    <span>{pendingPayment.trip_details.origin} ➔ {pendingPayment.trip_details.destination}</span>
                  </div>
                  <div className="summary-item">
                    <span>Ticket ID</span>
                    <span>#{pendingPayment.id}</span>
                  </div>
                  <div className="summary-item">
                    <span>Date</span>
                    <span>{pendingPayment.trip_details.date}</span>
                  </div>
                  <div className="total-row">
                    <span>Total</span>
                    <span>${pendingPayment.trip_details.price}</span>
                  </div>
                </div>
              </section>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
