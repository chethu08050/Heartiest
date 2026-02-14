# Face Recognition-Based Attendance System

A real-time AI-powered attendance system that detects and recognizes student faces using a webcam and automatically marks attendance into a database with timestamp tracking and an admin dashboard.

## Features

- **Real-time Face Detection**: Uses OpenCV and DeepFace for accurate face recognition
- **Face Registration**: Capture and register student faces with unique encodings
- **Attendance Tracking**: Automatically mark attendance with timestamps
- **Anti-Spoofing**: Basic liveness detection to prevent photo-based fraud
- **Admin Dashboard**: Comprehensive analytics and reporting
- **Secure Authentication**: JWT-based authentication system
- **Export Capabilities**: Export attendance data to CSV

## Tech Stack

- **Backend**: Python (FastAPI)
- **AI**: OpenCV + DeepFace for face recognition
- **Database**: MySQL (using SQLAlchemy ORM)
- **Frontend**: HTML + Tailwind CSS + JavaScript
- **Charts**: Chart.js for data visualization
- **Deployment**: Ready for production deployment

## Prerequisites

- Python 3.8 or higher
- MySQL database server
- Web camera for face detection
- pip package manager

## Installation

1. **Clone the repository** (if applicable) or create the project structure as outlined in the requirements

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up the database**:
   - Install MySQL server
   - Create a database named `face_attendance_db`
   - Update the database URL in `.env` file

5. **Configure environment variables**:
   Copy the `.env` file and update with your database credentials and secret keys:
   ```
   # Database Configuration
   DATABASE_URL=mysql+pymysql://username:password@localhost/face_attendance_db

   # Security Configuration
   SECRET_KEY=your-super-secret-and-long-random-string-here
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30

   # Face Recognition Configuration
   FACE_CONFIDENCE_THRESHOLD=0.6
   BLINK_THRESHOLD=0.25

   # Webcam Configuration
   WEBCAM_INDEX=0
   ```

6. **Download required models** (for face recognition):
   DeepFace will automatically download required models on first use, but you can pre-download them if needed.

## Usage

1. **Start the application**:
   ```bash
   cd face_attendance
   python -m uvicorn app.main:app --reload
   ```

2. **Access the application**:
   - Visit `http://localhost:8000` in your browser
   - Register students using the `/register` endpoint
   - Mark attendance using the `/attendance` endpoint
   - Access admin dashboard at `/dashboard` with credentials

3. **Default admin credentials**:
   - Username: `admin`
   - Password: `admin123`

## API Endpoints

### Authentication
- `POST /api/auth/token` - Get authentication token
- `GET /api/auth/users/me` - Get current user info

### Students
- `POST /api/students/` - Register a new student
- `GET /api/students/{student_id}` - Get student by ID
- `GET /api/students/` - Get all students
- `DELETE /api/students/{student_id}` - Delete a student

### Attendance
- `POST /api/attendance/mark` - Mark attendance for a student
- `GET /api/attendance/student/{student_id}` - Get attendance by student
- `GET /api/attendance/subject/{subject}` - Get attendance by subject
- `GET /api/attendance/date/{date}` - Get attendance by date
- `GET /api/attendance/recent` - Get recent attendance records

### Dashboard
- `GET /api/dashboard/stats` - Get attendance statistics
- `GET /api/dashboard/daily-stats` - Get daily attendance stats
- `POST /api/dashboard/export` - Export attendance to CSV
- `GET /api/dashboard/recent-activities` - Get recent activities

## Database Schema

### Students Table
- `id` (Primary Key, Auto-increment)
- `name` (VARCHAR(100), NOT NULL)
- `reg_no` (VARCHAR(50), UNIQUE, NOT NULL)
- `department` (VARCHAR(100), NOT NULL)
- `face_encoding` (TEXT, NOT NULL) - JSON string of face embedding
- `created_at` (DATETIME, DEFAULT CURRENT_TIMESTAMP)

### Attendance Table
- `id` (Primary Key, Auto-increment)
- `student_id` (Foreign Key to students.id)
- `subject` (VARCHAR(100), NOT NULL)
- `date` (DATE, NOT NULL)
- `time` (TIME, NOT NULL)
- `status` (VARCHAR(20), DEFAULT 'Present')
- `confidence_score` (FLOAT, optional)
- `created_at` (DATETIME, DEFAULT CURRENT_TIMESTAMP)

## Configuration

### Face Recognition Settings
- `FACE_CONFIDENCE_THRESHOLD`: Minimum confidence score for face recognition (0.0-1.0)
- `BLINK_THRESHOLD`: Threshold for blink detection in liveness check

### Security Settings
- `SECRET_KEY`: Secret key for JWT token encryption (change in production!)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration time

## Anti-Spoofing Implementation

The system implements basic liveness detection using:
- Face detection consistency checks
- Future enhancements could include blink detection and head movement analysis

## Performance Optimization

- Face encodings are cached for faster recognition
- Database indexes on frequently queried columns
- Efficient face matching algorithms
- Asynchronous operations where possible

## Deployment

For production deployment:

1. Use a production ASGI server like Gunicorn:
   ```bash
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. Set up a reverse proxy (nginx) for static files and SSL
3. Use environment-specific configuration
4. Implement proper logging
5. Set up database backups

## Troubleshooting

### Common Issues
- **Camera access denied**: Check browser permissions and ensure no other application is using the camera
- **Face recognition not working**: Ensure good lighting conditions and clear face visibility
- **Database connection errors**: Verify database URL in .env file

### Debugging Tips
- Check the console for JavaScript errors
- Review server logs for API errors
- Verify that all dependencies are installed correctly

## Security Considerations

- Never expose the `.env` file in version control
- Use strong passwords for admin accounts in production
- Implement rate limiting for API endpoints
- Sanitize all user inputs
- Use HTTPS in production

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.