# FraudSense AI: Complete Setup & Walkthrough Guide

This document provides step-by-step instructions for getting the FraudSense AI project running on Windows, macOS, and Linux.

---

## 1. Prerequisites (All Platforms)

Before starting, ensure you have the following installed on your machine:

1.  **Git:** To clone the repository. ([Download Git](https://git-scm.com/downloads))
2.  **Python 3.9+:** The programming language used. ([Download Python](https://www.python.org/downloads/))
3.  **Docker Desktop (Recommended):** The easiest way to run the service. ([Download Docker](https://www.docker.com/products/docker-desktop/))

---

## 2. Cloning the Repository (All Platforms)

Open your terminal or command prompt and run:

```bash
git clone https://github.com/Cyb3rflex/fraudsense-ai.git
cd fraudsense-ai
```

---

## 3. The Recommended Way: Using Docker

Docker abstracts away the differences between Windows, Mac, and Linux. This is the exact same command on all operating systems.

1.  Make sure Docker Desktop is open and running in the background.
2.  In your terminal (inside the `fraudsense-ai` folder), run:
    ```bash
    docker compose up --build
    ```
3.  Wait for the terminal to say: `Uvicorn running on http://0.0.0.0:8000`

*To stop the server later, press `Ctrl + C` in the terminal, or run `docker compose down`.*

---

## 4. The Developer Way: Running Locally without Docker

If you need to edit the Python code directly and see changes, follow the platform-specific instructions below to run it purely on Python.

### 🪟 Windows Setup

1.  **Open PowerShell or Command Prompt** in the project directory.
2.  **Create a Virtual Environment:**
    ```cmd
    python -m venv venv
    ```
3.  **Activate it:**
    ```cmd
    venv\Scripts\activate
    ```
    *(You should see `(venv)` appear at the start of your command prompt).*
4.  **Install Requirements:**
    ```cmd
    pip install -r requirements.txt
    ```
5.  **Train the initial model:**
    ```cmd
    python scripts/train.py --samples 10000
    ```
6.  **Run the actual API Server:**
    ```cmd
    uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
    ```

### 🍎 macOS / 🐧 Linux Setup

1.  **Open your Terminal** in the project directory.
2.  **Create a Virtual Environment:**
    ```bash
    python3 -m venv venv
    ```
3.  **Activate it:**
    ```bash
    source venv/bin/activate
    ```
    *(You should see `(venv)` appear at the start of your command prompt).*
4.  **Install Requirements:**
    ```bash
    pip install -r requirements.txt
    ```
5.  **Train the initial model:**
    ```bash
    python scripts/train.py --samples 10000
    ```
6.  **Run the actual API Server:**
    ```bash
    uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
    ```

---

## 5. How to Use the Dashboard Application

Once your server is running (either via Docker or Locally):

1.  Open your web browser (Chrome, Firefox, Safari, etc.).
2.  Go to the following URL:
    [http://localhost:8000/](http://localhost:8000/)
3.  You will see the **FraudSense AI Dashboard**.
4.  **Test a "Low Risk" Transaction:**
    *   Leave the default values as they are (Velocity: 5, Time Since Last: 30s).
    *   Click **"Analyze Risk Score"**.
    *   It should return a Low Risk probability.
5.  **Test a "High Risk" Transaction:**
    *   Change the **Amount** to something huge (e.g., `15000`).
    *   Change **Velocity** to `50` (50 transactions in 24 hours).
    *   Change **Secs Since Last Txn** to `2` (Meaning they just made a transaction 2 seconds ago).
    *   Click **"Analyze Risk Score"**.
    *   The model should flag this as High Risk.

---

## 6. How to Use the API (For Developers)

The backend also provides auto-generated API documentation.

1.  Go to [http://localhost:8000/docs](http://localhost:8000/docs)
2.  Click on the green `POST /api/v1/predict` block to expand it.
3.  Click the **"Try it out"** button on the right.
4.  You can edit the JSON payload directly in the browser and click **"Execute"** to see the raw JSON response from the server. This is useful for testing without the UI.
