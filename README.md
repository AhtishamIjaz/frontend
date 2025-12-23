# YOLO Detection & Training System 🚀

A high-performance, visually stunning web application for object detection and machine learning model management. Built with a modern **Glassmorphism** aesthetic, this system allows users to train YOLO models, run real-time predictions, and manage detection history through a seamless dashboard.

---

## ✨ Key Features

### 👤 **Advanced Authentication**
- **Secure Sign Up/Sign In**: Integrated with MySQL for persistent user management.
- **Password Protection**: Uses PBKDF2 hashing for industry-standard security.
- **Session Management**: Secure client-side session handling.

### 📊 **Interactive Dashboard**
- **Real-time Stats**: Track total models, training jobs, and successful predictions.
- **Dynamic Navigation**: Sleek sidebar for quick access to all system modules.
- **Responsive Layout**: Optimized for Desktop, Tablet, and Mobile screens.

### 🧠 **Model Training Interface**
- **Parameter Configuration**: Fine-tune training with custom Epochs, Batch Size, Learning Rate, and Number of Classes.
- **Model Selection**: Pre-configured support for **YOLO12**, **YOLOv8**, and variants.
- **External Integration**: Connects to remote training servers via managed API endpoints.
- **Job Tracking**: Monitor the status of your training jobs in real-time.

### 🔍 **YOLO Prediction System**
- **Drag-and-Drop Upload**: User-friendly image submission with instant previews.
- **Scanning Animation**: Visual feedback during the detection process for a premium feel.
- **Result Visualization**: Detailed display of predicted classes and confidence levels.
- **History Logging**: Automatically saves every prediction to the database for later review.

---

## 🛠️ Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | HTML5, CSS3 (Vanilla + Glassmorphism), JavaScript (ES6+), Bootstrap 5 |
| **Backend** | FastAPI (Python 3.10+), Uvicorn |
| **Database** | MySQL with SQLAlchemy ORM |
| **AI Integration** | YOLO (You Only Look Once) Object Detection |
| **Utilities** | Pydantic (Validation), Passlib (Hashing), Requests |

---

## 📂 Project Structure

```text
Front end/
├── main.py              # FastAPI Backend (APIs, ORM Logic)
├── models.py            # SQLAlchemy Database Models
├── database.py          # Database Connection Configuration
├── css/
│   └── style.css        # Custom Glassmorphism Styles & Animations
├── index.html           # Landing / Redirect Entrance
├── signin.html          # Modern Login Interface
├── signup.html          # Registration Interface
├── dashboard.html       # Management Dashboard
├── train.html           # Model Training & Settings
├── predict.html         # Image Detection & Results
├── .env                 # Environment Config (API Keys, DB Credentials)
├── start_app.bat        # One-click startup script
└── requirements.txt     # Python Dependencies
```

---

## 🎨 Frontend Design Rationale

The user interface was crafted with three core principles: **Modernity, Clarity, and Responsiveness.**

1.  **Glassmorphism Aesthetic**: We used semi-transparent surfaces with backdrop-filters (`blur`) to create a profound sense of depth and hierarchy.
2.  **Dynamic Micro-Animations**:
    *   **Scan Lines**: Added to the prediction page to give users visual confirmation that an AI model is "analyzing" their image.
    *   **Smooth Transitions**: Every card and button features hover states and fade-in animations for a premium feel.
3.  **Vanilla JS Architecture**: The frontend logic is built using clean, modular JavaScript without the overhead of heavy frameworks, ensuring blazing-fast load times and easy maintainability.

---

## 🚀 Getting Started

### 1. Prerequisites
- **Python 3.10+**
- **MySQL Server** running locally
- **Environment File**: Configure your `.env` with the following:
  ```env
  DB_USER=root
  DB_PASSWORD=your_password
  DB_HOST=localhost
  DB_NAME=mynewdatabase
  PREDICTION_ENDPOINT=https://your-ngrok-url.app/predict
  TRAIN_START_ENDPOINT=https://your-ngrok-url.app/train/start
  ```

### 2. Installation
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the application:
   ```bash
   python main.py
   ```
   *The backend will automatically create all necessary MySQL tables on first run.*

### 3. Usage
- Open your browser to `http://localhost:8000` (or `http://localhost:5500` if using a live server).
- Start by creating an account via `signup.html`.
- Navigate to the **Predict** page to test detections or the **Train** page to configure your AI models.

---

## 📞 Support & Contribution

This project is tailored for advanced spatial analysis and object detection. For enhancements or issues, please refer to the internal documentation or contact the lead developer.

**Status**: ✅ System Active & Integrated.
