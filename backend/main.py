import os
import zipfile
import io
import shutil
from typing import List
from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import sqlite3

from vision_api import analyze_image_with_vision_model
from image_processor import generate_creative

app = FastAPI(title="Dealership Creative API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = "database.db"
ASSETS_BASE_DIR = os.path.join("..", "..", "assets", "Dealership-panels")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.post("/api/login")
def login(credentials: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ? AND password_hash = ?", 
                (credentials.get("username", ""), credentials.get("password", "")))
    user = cur.fetchone()
    conn.close()
    if user:
        return {"success": True, "message": "Login successful"}
    return JSONResponse(status_code=401, content={"success": False, "message": "Invalid credentials"})


@app.get("/api/accounts")
def get_accounts():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, brand_name FROM accounts")
    accounts = [dict(row) for row in cur.fetchall()]
    return {"accounts": accounts}

@app.get("/api/dealerships/{account_id}")
def get_dealerships(account_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, dealership_name, assets_folder FROM dealerships WHERE account_id = ?", (account_id,))
    dealers = [dict(row) for row in cur.fetchall()]
    return {"dealerships": dealers}

@app.post("/api/generate")
async def generate_creatives(
    background: UploadFile = File(...),
    dealership_ids: str = Form(...), # comma separated IDs
    formats: str = Form(...), # comma separated: "1080x1080,1080x1350"
    include_logo: str = Form("true"),
    custom_logo: UploadFile = File(None)
):
    try:
        # Save temp background
        temp_bg_path = f"temp_bg_{background.filename}"
        with open(temp_bg_path, "wb") as buffer:
            shutil.copyfileobj(background.file, buffer)
            
        custom_logo_path = None
        if include_logo.lower() == 'true' and custom_logo:
             custom_logo_path = f"temp_logo_{custom_logo.filename}"
             with open(custom_logo_path, "wb") as buffer:
                 shutil.copyfileobj(custom_logo.file, buffer)

        print("Calling Vision Model for Smart Alignment...")
        ai_decisions = analyze_image_with_vision_model(temp_bg_path)
        
        dealer_ids = [int(x) for x in dealership_ids.split(',')]
        target_formats = [(int(f.split('x')[0]), int(f.split('x')[1])) for f in formats.split(',')]
        
        conn = get_db()
        cur = conn.cursor()
        
        output_zips = io.BytesIO()
        with zipfile.ZipFile(output_zips, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
            for d_id in dealer_ids:
                cur.execute("SELECT d.dealership_name, d.assets_folder, a.brand_name FROM dealerships d JOIN accounts a ON d.account_id = a.id WHERE d.id = ?", (d_id,))
                dealer = cur.fetchone()
                if not dealer: continue
                
                brand_folder = "Tata-dealers" if dealer['brand_name'] == "Tata" else "VW-dealers"
                dealer_asset_dir = os.path.join(ASSETS_BASE_DIR, brand_folder, dealer['assets_folder'])
                
                for fmt in target_formats:
                    # Generate Image
                    img = generate_creative(temp_bg_path, dealer_asset_dir, fmt, ai_decisions,
                                            include_logo=(include_logo.lower() == 'true'),
                                            custom_logo_path=custom_logo_path)
                    
                    # Convert to bytes
                    img_byte_arr = io.BytesIO()
                    img.save(img_byte_arr, format='JPEG', quality=90)
                    img_byte_arr.seek(0)
                    
                    # Save into zip
                    filename = f"{dealer['dealership_name'].replace(' ', '_')}_{fmt[0]}x{fmt[1]}.jpg"
                    zf.writestr(filename, img_byte_arr.getvalue())
                    
        os.remove(temp_bg_path)
        if custom_logo_path and os.path.exists(custom_logo_path):
             os.remove(custom_logo_path)
        
        output_zips.seek(0)
        return StreamingResponse(
            output_zips,
            media_type="application/zip",
            headers={"Content-Disposition": f"attachment; filename=creatives.zip"}
        )
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        if 'temp_bg_path' in locals() and os.path.exists(temp_bg_path): os.remove(temp_bg_path)
        if 'custom_logo_path' in locals() and custom_logo_path and os.path.exists(custom_logo_path): os.remove(custom_logo_path)
        return JSONResponse(status_code=500, content={"error": str(e)})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
