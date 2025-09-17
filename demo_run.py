#!/usr/bin/env python3
"""
Script to run the PM Internship Matching demo
"""
import os
import sys
import subprocess
import time
import webbrowser

def run_command(command, cwd=None):
    """Run a shell command and return the result"""
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            cwd=cwd,
            capture_output=True, 
            text=True
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def main():
    print("Setting up PM Internship Matching Demo...")

    # Check if Python is available
    success, stdout, stderr = run_command("python --version")
    if not success:
        success, stdout, stderr = run_command("python3 --version")
        if not success:
            print("Error: Python is not installed or not in PATH")
            return False
    
    print("✓ Python found")
    
    # Create virtual environment if it does not exist
    if not os.path.exists(".venv"):
        print("Creating virtual environment...")
        success, stdout, stderr = run_command("python -m venv .venv")
        if not success:
            print("Error creating virtual environment:", stderr)
            return False
        print("✓ Virtual environment created")
    
    # Determine the correct pip path for Windows or Linux/Mac
    if sys.platform == "win32":
        pip_cmd = ".venv\\Scripts\\pip"
        python_cmd = ".venv\\Scripts\\python"
    else:
        pip_cmd = ".venv/bin/pip"
        python_cmd = ".venv/bin/python"
    
    # Install backend dependencies
    print("Installing backend dependencies...")
    success, stdout, stderr = run_command(f"{pip_cmd} install -r backend/requirements.txt")
    if not success:
        print("Error installing dependencies:", stderr)
        return False
    print("✓ Backend dependencies installed")
    
    # Prepare demo models
    print("Preparing demo models...")
    success, stdout, stderr = run_command(f"{python_cmd} backend/prepare_demo_models.py")
    if not success:
        print("Error preparing demo models:", stderr)
        return False
    print("✓ Demo models prepared")
    
    # Start backend server
    print("Starting backend server...")
    backend_process = subprocess.Popen(
        [python_cmd, "backend/app.py"],
        cwd=".",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait for server to start
    time.sleep(3)
    
    # Check if backend server is running
    success, stdout, stderr = run_command("curl -s http://localhost:5000/api/v1/health")
    if not success or '"status":"ok"' not in stdout:
        print("Error starting backend server:", stderr)
        backend_process.terminate()
        return False
    
    print("✓ Backend server is running")
    
    # Start frontend server
    print("Starting frontend server...")
    frontend_process = subprocess.Popen(
        ["npx", "serve", "frontend", "-p", "3000"],
        cwd=".",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait for frontend to start
    time.sleep(2)
    
    # Open browser
    print("Opening application in browser...")
    webbrowser.open("http://localhost:3000")
    
    print("\nDemo is now running!")
    print("Backend: http://localhost:5000")
    print("Frontend: http://localhost:3000")
    print("\nPress Ctrl+C to stop the servers")
    
    try:
        # Keep the servers running
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        print("\nShutting down servers...")
        backend_process.terminate()
        frontend_process.terminate()
        print("Servers stopped")
    
    return True

if __name__ == "__main__":
    main()
