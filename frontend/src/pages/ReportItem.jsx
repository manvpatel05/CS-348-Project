import { useState } from 'react';
import './ReportItem.css';

function ReportItem({ user }) {
  const [reportType, setReportType] = useState('lost');
  const [formData, setFormData] = useState({
    name: '',
    type: '',
    color: '',
    description: '',
    location: '',
    date_reported: new Date().toISOString().split('T')[0]
  });
  const [imageFile, setImageFile] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
    setError('');
  };

  const handleImageChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setImageFile(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const uploadImage = async () => {
    if (!imageFile) return null;

    const imageFormData = new FormData();
    imageFormData.append('file', imageFile);

    try {
      const response = await fetch('http://localhost:5001/api/upload', {
        method: 'POST',
        body: imageFormData
      });

      const data = await response.json();

      if (response.ok) {
        return data.url;
      } else {
        throw new Error(data.error || 'Failed to upload image');
      }
    } catch (err) {
      throw new Error('Failed to upload image: ' + err.message);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      // First, upload the image if one was selected
      let imageUrl = null;
      if (imageFile) {
        imageUrl = await uploadImage();
      }

      // Create the item
      const itemResponse = await fetch('http://localhost:5001/api/items', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: formData.name,
          type: formData.type,
          color: formData.color,
          description: formData.description,
          image_url: imageUrl
        })
      });

      const itemData = await itemResponse.json();

      if (!itemResponse.ok) {
        throw new Error(itemData.error || 'Failed to create item');
      }

      // Create the report
      const reportResponse = await fetch('http://localhost:5001/api/reports', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_id: user.id,
          item_id: itemData.item_id,
          report_type: reportType,
          location: formData.location,
          date_reported: formData.date_reported,
          status: 'open',
          image_url: imageUrl
        })
      });

      const reportData = await reportResponse.json();

      if (!reportResponse.ok) {
        throw new Error(reportData.error || 'Failed to create report');
      }

      // Success!
      setSuccess(true);
      setFormData({
        name: '',
        type: '',
        color: '',
        description: '',
        location: '',
        date_reported: new Date().toISOString().split('T')[0]
      });
      setImageFile(null);
      setImagePreview(null);

      setTimeout(() => {
        setSuccess(false);
      }, 5000);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="report-page">
      <div className="report-container">
        <h1>Report an Item</h1>
        <p className="page-description">
          Help reunite lost items with their owners or claim found items by filing a report.
        </p>

        {success && (
          <div className="success-banner">
            <h3>Report submitted successfully!</h3>
            <p>Your {reportType} item report has been created. You can view it in "My Reports".</p>
          </div>
        )}

        {error && <div className="error-message">{error}</div>}

        <div className="report-type-selector">
          <button
            className={`type-btn ${reportType === 'lost' ? 'active' : ''}`}
            onClick={() => setReportType('lost')}
          >
            I Lost Something
          </button>
          <button
            className={`type-btn ${reportType === 'found' ? 'active' : ''}`}
            onClick={() => setReportType('found')}
          >
            I Found Something
          </button>
        </div>

        <form onSubmit={handleSubmit} className="report-form">
          <div className="form-section">
            <h2>Item Details</h2>

            <div className="form-group">
              <label htmlFor="name">Item Name *</label>
              <input
                type="text"
                id="name"
                name="name"
                value={formData.name}
                onChange={handleInputChange}
                placeholder="e.g., iPhone 13, Blue Backpack"
                required
              />
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="type">Category</label>
                <select
                  id="type"
                  name="type"
                  value={formData.type}
                  onChange={handleInputChange}
                >
                  <option value="">Select a category</option>
                  <option value="Electronics">Electronics</option>
                  <option value="Clothing">Clothing</option>
                  <option value="Accessories">Accessories</option>
                  <option value="Books">Books</option>
                  <option value="Keys">Keys</option>
                  <option value="Wallet">Wallet</option>
                  <option value="Other">Other</option>
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="color">Color</label>
                <input
                  type="text"
                  id="color"
                  name="color"
                  value={formData.color}
                  onChange={handleInputChange}
                  placeholder="e.g., Blue, Red"
                />
              </div>
            </div>

            <div className="form-group">
              <label htmlFor="description">Description</label>
              <textarea
                id="description"
                name="description"
                value={formData.description}
                onChange={handleInputChange}
                placeholder="Provide any additional details that could help identify the item..."
                rows="4"
              />
            </div>

            <div className="form-group">
              <label htmlFor="image">Upload Photo</label>
              <input
                type="file"
                id="image"
                accept="image/*"
                onChange={handleImageChange}
                className="file-input"
              />
              {imagePreview && (
                <div className="image-preview">
                  <img src={imagePreview} alt="Preview" />
                  <button
                    type="button"
                    onClick={() => {
                      setImageFile(null);
                      setImagePreview(null);
                    }}
                    className="remove-image-btn"
                  >
                    Remove
                  </button>
                </div>
              )}
            </div>
          </div>

          <div className="form-section">
            <h2>Location & Date</h2>

            <div className="form-group">
              <label htmlFor="location">
                {reportType === 'lost' ? 'Where did you lose it?' : 'Where did you find it?'} *
              </label>
              <input
                type="text"
                id="location"
                name="location"
                value={formData.location}
                onChange={handleInputChange}
                placeholder="e.g., Lawson Computer Science Building, Room 1142"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="date_reported">
                {reportType === 'lost' ? 'When did you lose it?' : 'When did you find it?'} *
              </label>
              <input
                type="date"
                id="date_reported"
                name="date_reported"
                value={formData.date_reported}
                onChange={handleInputChange}
                max={new Date().toISOString().split('T')[0]}
                required
              />
            </div>
          </div>

          <button type="submit" className="submit-btn" disabled={loading}>
            {loading ? 'Submitting...' : `Submit ${reportType === 'lost' ? 'Lost' : 'Found'} Report`}
          </button>
        </form>
      </div>
    </div>
  );
}

export default ReportItem;
