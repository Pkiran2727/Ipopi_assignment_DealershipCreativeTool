# Auto Dealership Creative Generator

A web-based tool to automate the generation of dealership marketing creatives by combining a background image, dealership information panel, and brand logo — with intelligent AI-powered automation.

## Approach

The project follows a **client-server architecture**:

- **Frontend (React + Vite)**: A single-page application that provides the user interface — brand selection dropdown, dealership multi-select checkboxes, format selection, background image upload, and logo asset configuration. On form submission, it sends all data as `multipart/form-data` to the backend and receives a ZIP file download.

- **Backend (FastAPI + Python)**: A REST API server that handles authentication, serves data from the SQLite database, and performs the core creative generation. When a generate request is received:
  1. The uploaded background image is sent to a **Qwen3-VL-30B vision-language model** hosted on Hugging Face Spaces via the `gradio_client` library.
  2. The AI analyzes the image and returns recommendations: where to place the dealership panel (top/bottom) so it doesn't obstruct the main subject (e.g., the car), and whether to use a light or dark logo variant based on background brightness.
  3. The image processor then smart-crops the background to the target aspect ratio (no whitespace, no stretching), overlays the dealership panel and logo using Pillow, and packages all generated images into a ZIP file.

- **Database (SQLite)**: Stores admin user credentials, brand/account information, and dealership-to-brand mappings. Pre-populated via `database.sql`.

## Assumptions

- The **assets folder** (containing dealership panels, logos, and sample images) is placed at the same directory level as the `DealershipCreativeTool` folder, i.e., `../../assets/Dealership-panels` relative to the backend.
- Each dealership folder follows the naming convention from the database `assets_folder` column and contains: `template.png`, `logo-light.png`, and `logo-dark.png`.
- The **Hugging Face Space** (`Qwen/Qwen3-VL-30B-A3B-Demo`) is publicly accessible. If it is down or rate-limited, the system gracefully falls back to default settings (panel at bottom, light logo). Response time for the vision model varies between **30 seconds to 3 minutes** depending on Hugging Face server load and internet speed.
- Only **Tata** and **Volkswagen** brands are pre-configured, as those are the only dealership assets provided. Kia was mentioned as an example in the document but no Kia assets were supplied.

## Dependencies

### Backend (Python 3.10+)
| Package | Purpose |
|---------|---------|
| `fastapi` | Web API framework |
| `uvicorn` | ASGI server to run FastAPI |
| `python-multipart` | File upload handling in FastAPI |
| `Pillow` | Image processing (crop, resize, overlay) |
| `opencv-python-headless` | Computer vision matrix calculations |
| `numpy` | Numeric array operations for image processing |
| `gradio-client` | Client for calling Hugging Face Spaces (AI model) |

### Frontend (Node.js v18+)
| Package | Purpose |
|---------|---------|
| `react` | UI component framework |
| `react-dom` | React DOM rendering |
| `axios` | HTTP client for API calls |
| `tailwindcss` | Utility-first CSS framework |
| `vite` | Build tool and dev server |

## Prerequisites
- **Node.js** v18+
- **Python** 3.10+
- **SQLite** (pre-configured, no separate installation needed)
- **Internet connection** (required for the AI vision model on Hugging Face)

## Installation & Setup

### Database
1. The SQLite database `database.db` is already initialized in the `backend` folder. If you need to re-initialize:
   ```bash
   cd backend
   sqlite3 database.db < ../database.sql
   ```

2. **Default Admin Login Credentials:**
   - **Username:** `admin`
   - **Password:** `admin123`

### Backend Setup
1. Open a terminal and navigate to the `backend` folder:
   ```bash
   cd backend
   ```
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the FastAPI server:
   ```bash
   uvicorn main:app --reload --port 8080
   ```
   The backend runs at `http://127.0.0.1:8080`.

### Frontend Setup
1. Open a **new terminal** and navigate to the `frontend` folder:
   ```bash
   cd frontend
   ```
2. Install Node packages:
   ```bash
   npm install
   ```
3. Start the dev server:
   ```bash
   npm run dev
   ```
4. Open the web app at `http://localhost:5173`.

## How to Test

1. Open `http://localhost:5173` in a browser.
2. Log in with **admin / admin123**.
3. Select a brand (Tata or Volkswagen) from the dropdown.
4. Select one or more dealerships (or click "Select All").
5. Choose output formats: Instagram Post (1080×1080), Portrait (1080×1350), Story (1080×1920).
6. Upload a background image (JPG/PNG).
7. Optionally toggle logo on/off, or upload a custom logo.
8. Click **"Generate Bulk Creatives"** — wait for the AI model to process (30s–3 min).
9. A `creatives.zip` file will be downloaded containing all generated images.

## Intelligent Automation Features

- **Smart Panel Alignment**: Uses a Qwen3-VL-30B vision-language model (via Hugging Face) to analyze the uploaded background image and determine optimal text panel placement (top vs bottom) to avoid obstructing the primary subject.
- **Smart Scaling**: Background images are dynamically center-cropped using calculated aspect ratios to fit target dimensions (1080×1080, 1080×1350, 1080×1920) with no whitespace borders and no unnatural stretching.
- **Auto-Logo Selection**: The AI analyzes background brightness at the overlay region and automatically selects the appropriate logo variant (light or dark) to ensure visual contrast.
- **Graceful Fallback**: If the AI service is unavailable, the system falls back to safe defaults (panel at bottom, light logo) with 3 retry attempts before fallback.

## Project Structure

```
DealershipCreativeTool/
├── README.md              # This file
├── database.sql           # SQL dump to recreate the database
├── backend/
│   ├── main.py            # FastAPI server with all API endpoints
│   ├── vision_api.py      # AI model integration (Hugging Face)
│   ├── image_processor.py # Image crop, resize, and overlay logic
│   ├── requirements.txt   # Python dependencies
│   └── database.db        # Pre-initialized SQLite database
└── frontend/
    ├── index.html         # HTML entry point
    ├── package.json       # Node.js dependencies
    ├── vite.config.js     # Vite configuration
    ├── tailwind.config.js # TailwindCSS configuration
    └── src/
        ├── main.jsx       # React entry point
        ├── App.jsx        # Main application component
        └── index.css      # Global styles
```
