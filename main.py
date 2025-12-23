from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from passlib.context import CryptContext
from sqlalchemy.orm import Session
import os
import requests
from dotenv import load_dotenv

# Import ORM components
import models
from database import engine, get_db

# Load env variables (still useful for other things even if DB handles it)
load_dotenv()

# App Init
app = FastAPI(title="ML Dashboard Backend")

# Create Database Tables (The "Magic" of ORM - Auto creates tables if they don't exist)
models.Base.metadata.create_all(bind=engine)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Password Hashing
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# Pydantic Models (Data Validation)
class UserSignup(BaseModel):
    first_name: str
    last_name: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class TrainingJobCreate(BaseModel):
    user_id: int
    model_name: str
    # Add other fields if needed for training config

class SettingsUpdate(BaseModel):
    user_id: int
    model_name: str
    epochs: int
    batch_size: int
    learning_rate: str
    num_classes: int

# Endpoints
@app.get("/api/health")
def health():
    return {"status": "ok", "backend": "FastAPI (ORM)", "db_status": "connected"}

@app.post("/api/signup")
def signup(user: UserSignup, db: Session = Depends(get_db)):
    # 1. Check if user exists
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        return JSONResponse(status_code=409, content={"success": False, "message": "Email already registered"})
    
    # 2. Hash password
    hashed_pw = pwd_context.hash(user.password)
    
    # 3. Create ORM Object
    new_user = models.User(
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        password_hash=hashed_pw
    )
    
    # 4. Add to transaction and commit
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user) # Get the ID back
        
        return {
            "success": True, 
            "message": "Account created", 
            "user": {"id": new_user.id, "email": new_user.email}
        }
    except Exception as e:
        print(f"Signup Error: {e}")
        return JSONResponse(status_code=500, content={"success": False, "message": "Database error"})

@app.post("/api/signin")
def signin(user_data: UserLogin, db: Session = Depends(get_db)):
    # 1. Query for user
    user = db.query(models.User).filter(models.User.email == user_data.email).first()
    
    # 2. Check password
    if user and pwd_context.verify(user_data.password, user.password_hash):
        return {
            "success": True, 
            "token": f"token_{user.id}", 
            "user": {
                "id": user.id, 
                "first_name": user.first_name, 
                "email": user.email
            }
        }
    
    return JSONResponse(status_code=401, content={"success": False, "message": "Invalid credentials"})

@app.post("/api/training/submit")
def submit_training(job: TrainingJobCreate, db: Session = Depends(get_db)):
    train_start_url = os.getenv("TRAIN_START_ENDPOINT")
    
    # 1. Start External Training
    if train_start_url:
        try:
            # Fetch user's current settings from DB to send complete config
            settings = db.query(models.Settings).filter(models.Settings.user_id == job.user_id).first()
            
            payload = {
                "model_name": job.model_name,
                "epochs": settings.epochs if settings else 50,
                "batch_size": settings.batch_size if settings else 32,
                "learning_rate": settings.learning_rate if settings else "0.001",
                "num_classes": settings.num_classes if settings else 10
            }
            
            headers = {'ngrok-skip-browser-warning': 'true'}
            print(f"\n[DEBUG] Attempting to start training at external URL: {train_start_url}")
            print(f"[DEBUG] Payload: {payload}")
            
            # Forward request to external backend
            response = requests.post(train_start_url, json=payload, headers=headers, timeout=30)
            
            print(f"[DEBUG] External Response Code: {response.status_code}")
            
            if response.status_code != 200:
                print(f"[Err] External Train API returned error: {response.text}")
                return JSONResponse(status_code=502, content={
                    "success": False, 
                    "message": f"External Training API failed ({response.status_code}). Please check if the ngrok service is active."
                })

        except requests.exceptions.Timeout:
            print("[Err] External Train API timed out")
            return JSONResponse(status_code=504, content={"success": False, "message": "External training service timed out."})
        except Exception as e:
            print(f"[Err] External Train Start failed: {e}")
            return JSONResponse(status_code=502, content={
                "success": False, 
                "message": f"Could not connect to external training service: {str(e)}"
            })

    # 2. Record locally
    try:
        new_job = models.TrainingJob(
            user_id=job.user_id,
            model_name=job.model_name,
            status='In Progress',
            accuracy='Pending'
        )
        db.add(new_job)
        db.commit()
        db.refresh(new_job)
        return {"success": True, "job_id": new_job.id, "message": "Training job started and recorded"}
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="DB Error")

@app.post("/api/training/stop")
def stop_training(user_id: int = Form(...), db: Session = Depends(get_db)):
    train_stop_url = os.getenv("TRAIN_STOP_ENDPOINT")
    
    if train_stop_url:
        try:
            headers = {'ngrok-skip-browser-warning': 'true'}
            print(f"[DEBUG] Attempting to stop training at external URL: {train_stop_url}")
            
            # Forward request to external backend
            response = requests.post(train_stop_url, headers=headers, timeout=20)
            
            print(f"[DEBUG] External Stop Response Code: {response.status_code}")
            
            if response.status_code != 200:
                print(f"[Err] External Stop API returned error: {response.text}")
                return JSONResponse(status_code=502, content={
                    "success": False, 
                    "message": f"External Stop API failed ({response.status_code})."
                })

        except Exception as e:
            print(f"[Err] External Stop failed: {e}")
            return JSONResponse(status_code=502, content={
                "success": False, 
                "message": f"Could not connect to external stop service: {str(e)}"
            })

    # Update local DB if there's an active job
    try:
        active_job = db.query(models.TrainingJob).filter(
            models.TrainingJob.user_id == user_id,
            models.TrainingJob.status == 'In Progress'
        ).order_by(models.TrainingJob.created_at.desc()).first()
        
        if active_job:
            active_job.status = 'Stopped'
            db.commit()
            return {"success": True, "message": "Training job stopped and recorded"}
        
        return {"success": True, "message": "No active training job found locally, but stop signal sent to server"}
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="DB Error")


def get_jobs(user_id: int, db: Session = Depends(get_db)):
    jobs = db.query(models.TrainingJob).filter(models.TrainingJob.user_id == user_id).order_by(models.TrainingJob.created_at.desc()).all()
    # Convert to dict list usually handled by Pydantic response_model, but manual here for simplicity matching old response
    jobs_list = []
    for j in jobs:
        jobs_list.append({
            "id": j.id,
            "model_name": j.model_name,
            "status": j.status,
            "created_at": str(j.created_at)
        })
    return {"success": True, "jobs": jobs_list}

@app.get("/api/settings/{user_id}")
def get_settings(user_id: int, db: Session = Depends(get_db)):
    train_config_url = os.getenv("TRAIN_CONFIG_ENDPOINT")
    external_settings = None

    # Try fetching from friend's backend first
    if train_config_url:
        try:
            headers = {'ngrok-skip-browser-warning': 'true'}
            print(f"[DEBUG] Fetching external config from: {train_config_url}")
            response = requests.get(train_config_url, headers=headers, timeout=10)
            print(f"[DEBUG] External Config Response Code: {response.status_code}")
            if response.status_code == 200:
                external_settings = response.json()
                print(f"[DEBUG] Fetched External Settings: {external_settings}")
            else:
                print(f"[Warn] External Settings returned {response.status_code}")
        except Exception as e:
            print(f"[Warn] External Settings fetch failed: {e}")

    # If external fetch succeeded and returned parameters, use them
    if external_settings:
        # Map external fields to our expected format if they differ
        # Assuming format matches or we use defaults for missing
        return {
            "success": True,
            "settings": {
                "model_name": external_settings.get("model_name") or external_settings.get("model_name", "yolo12"),
                "epochs": external_settings.get("epochs", 50),
                "batch_size": external_settings.get("batch_size", 32),
                "learning_rate": external_settings.get("learning_rate", "0.001"),
                "num_classes": external_settings.get("num_classes", 10)
            }
        }

    # Fallback to local DB
    settings = db.query(models.Settings).filter(models.Settings.user_id == user_id).first()
    if not settings:
        settings = models.Settings(user_id=user_id)
        db.add(settings)
        db.commit()
        db.refresh(settings)
    
    return {
        "success": True,
        "settings": {
            "model_name": settings.model_name,
            "epochs": settings.epochs,
            "batch_size": settings.batch_size,
            "learning_rate": settings.learning_rate,
            "num_classes": settings.num_classes
        }
    }

@app.post("/api/settings/update")
def update_settings(data: SettingsUpdate, db: Session = Depends(get_db)):
    train_config_url = os.getenv("TRAIN_CONFIG_ENDPOINT")
    
    # 1. Update External Backend
    if train_config_url:
        try:
            payload = {
                "model_name": data.model_name,
                "epochs": data.epochs,
                "batch_size": data.batch_size,
                "learning_rate": data.learning_rate,
                "num_classes": data.num_classes
            }
            headers = {'ngrok-skip-browser-warning': 'true'}
            requests.post(train_config_url, json=payload, headers=headers, timeout=10)
        except Exception as e:
            print(f"[Err] External Settings update failed: {e}")

    # 2. Update Local DB
    settings = db.query(models.Settings).filter(models.Settings.user_id == data.user_id).first()
    if not settings:
        settings = models.Settings(user_id=data.user_id)
        db.add(settings)
    
    settings.model_name = data.model_name
    settings.epochs = data.epochs
    settings.batch_size = data.batch_size
    settings.learning_rate = data.learning_rate
    settings.num_classes = data.num_classes
    
    db.commit()
    return {"success": True, "message": "Settings updated"}

@app.get("/api/models")
def get_models():
    return {"success": True, "models": [{"name": "yolo12"}, {"name": "yolov8"}, {"name": "yolo12s"}, {"name": "yolo12n"}]}

@app.post("/api/predict")
async def predict(
    user_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    prediction_endpoint = os.getenv("PREDICTION_ENDPOINT")
    
    if not prediction_endpoint:
         return JSONResponse(status_code=500, content={"success": False, "message": "Prediction endpoint not configured"})

    # Read file content to send
    file_content = await file.read()
    files = {'file': (file.filename, file_content, file.content_type)}
    
    # Initial defaults to track logic flow
    prediction_result = "Backend Processing..."
    confidence = "0%"
    
    try:
        # Add header to skip ngrok browser warning
        headers = {'ngrok-skip-browser-warning': 'true'}
        
        # Forward request to external endpoint
        response = requests.post(prediction_endpoint, files=files, headers=headers, timeout=30)
        response.raise_for_status()
        
        try:
            result_data = response.json()
        except Exception:
            return JSONResponse(status_code=502, content={"success": False, "message": "External API did not return valid JSON (maybe it returned an error page?)"})
        

        # Debugging for the user
        print(f"\n[DEBUG] API Status: {response.status_code}")
        print(f"[DEBUG] API Body: {result_data}\n")
        
        predictions = []
        if isinstance(result_data, list):
            predictions = result_data
        elif isinstance(result_data, dict):
            predictions = result_data.get("predictions", [])
            if not predictions:
                common_keys = ["class_name", "prediction", "class", "label", "result"]
                if any(k in result_data for k in common_keys):
                    predictions = [result_data]

        if predictions and len(predictions) > 0:
            top_pred = predictions[0] if isinstance(predictions, list) else predictions
            if isinstance(top_pred, dict):
                prediction_result = (
                    top_pred.get("class_name") or 
                    top_pred.get("prediction") or 
                    top_pred.get("class") or 
                    top_pred.get("label") or
                    top_pred.get("result", "Unknown Result")
                )
                
                raw_conf = top_pred.get("confidence") or top_pred.get("score") or top_pred.get("accuracy")
                if raw_conf is not None:
                    try:
                        val = float(raw_conf)
                        if val <= 1.0:
                            confidence = f"{val * 100:.1f}%"
                        else:
                            confidence = f"{val:.1f}%"
                    except:
                        confidence = str(raw_conf)
            else:
                prediction_result = str(top_pred)
        else:
            prediction_result = "No Objects Detected"
            confidence = "0%"
        
        print(f"[DEBUG] Final Results: class={prediction_result}, conf={confidence}")

        # Create DB record
        try:
            new_pred = models.Prediction(
                user_id=user_id,
                image_name=file.filename,
                prediction_result=str(prediction_result),
                confidence=str(confidence)
            )
            db.add(new_pred)
            db.commit()
        except Exception as db_err:
            print(f"[Err] DB Log failed: {db_err}")
        
        return {
            "success": True,
            "prediction": prediction_result,
            "confidence": confidence,
            "filename": file.filename
        }
        
    except requests.RequestException as e:
        print(f"External Prediction Error: {e}")
        return JSONResponse(status_code=502, content={"success": False, "message": f"External API Error: {str(e)}"})
    except Exception as e:
        print(f"Server Error: {e}")
        return JSONResponse(status_code=500, content={"success": False, "message": f"Internal Server Error: {str(e)}"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
