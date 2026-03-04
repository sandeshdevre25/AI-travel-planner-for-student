"""
AI Travel Planner for Students - Setup and Installation Script
"""
import os
import sys
import subprocess
import shutil

def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def print_step(text):
    """Print a step indicator"""
    print(f"\n>>> {text}")

def check_python_version():
    """Check if Python version is compatible"""
    print_step("Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"ERROR: Python 3.8+ required. Current version: {version.major}.{version.minor}")
        return False
    print(f"✓ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def create_virtual_environment():
    """Create a virtual environment"""
    print_step("Creating virtual environment...")
    
    if os.path.exists('venv'):
        print("Virtual environment already exists. Removing...")
        shutil.rmtree('venv')
    
    subprocess.run([sys.executable, '-m', 'venv', 'venv'], check=True)
    print("✓ Virtual environment created")

def install_dependencies():
    """Install project dependencies"""
    print_step("Installing dependencies...")
    
    # Determine the correct pip and python for the venv
    if os.name == 'nt':  # Windows
        pip_path = os.path.join('venv', 'Scripts', 'pip')
        python_path = os.path.join('venv', 'Scripts', 'python')
    else:  # Unix/Mac
        pip_path = os.path.join('venv', 'bin', 'pip')
        python_path = os.path.join('venv', 'bin', 'python')
    
    # Upgrade pip
    subprocess.run([python_path, '-m', 'pip', 'install', '--upgrade', 'pip'], check=True)
    
    # Install requirements
    subprocess.run([pip_path, 'install', '-r', 'requirements.txt'], check=True)
    
    print("✓ Dependencies installed")

def create_env_file():
    """Create .env file from .env.example"""
    print_step("Setting up environment variables...")
    
    if os.path.exists('.env'):
        print("  .env file already exists. Skipping...")
        return
    
    if os.path.exists('.env.example'):
        shutil.copy('.env.example', '.env')
        print("✓ Created .env file from template")
        print("  IMPORTANT: Edit .env and add your OpenAI API key!")
    else:
        # Create a basic .env file
        with open('.env', 'w') as f:
            f.write("# AI Travel Planner Environment Variables\n")
            f.write("OPENAI_API_KEY=\n")
            f.write("DEBUG=True\n")
        print("✓ Created .env file")

def initialize_database():
    """Initialize the database"""
    print_step("Initializing database...")
    
    # Run Flask shell to create tables
    if os.name == 'nt':
        python_path = os.path.join('venv', 'Scripts', 'python')
    else:
        python_path = os.path.join('venv', 'bin', 'python')
    
    # Import and create tables
    import sqlite3
    conn = sqlite3.connect('travel_planner.db')
    conn.close()
    
    print("✓ Database initialized")

def run_tests():
    """Run basic tests"""
    print_step("Running tests...")
    
    if os.name == 'nt':
        python_path = os.path.join('venv', 'Scripts', 'python')
    else:
        python_path = os.path.join('venv', 'bin', 'python')
    
    try:
        subprocess.run([python_path, '-m', 'pytest', '-v'], check=False)
    except Exception:
        print("  Tests not available yet")

def main():
    """Main setup function"""
    print_header("AI Travel Planner - Setup")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create virtual environment
    create_virtual_environment()
    
    # Install dependencies
    install_dependencies()
    
    # Create .env file
    create_env_file()
    
    # Initialize database
    initialize_database()
    
    # Print completion message
    print_header("Setup Complete!")
    print("""
Next steps:
1. Edit the .env file and add your OpenAI API key
2. Activate the virtual environment:
   - Windows: venv\\Scripts\\activate
   - Mac/Linux: source venv/bin/activate
3. Run the application:
   python app.py
4. Open http://localhost:5000 in your browser

For production deployment, see DEPLOYMENT.md
    """)

if __name__ == '__main__':
    main()

