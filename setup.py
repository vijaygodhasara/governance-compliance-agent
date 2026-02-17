#!/usr/bin/env python3
"""Setup Script for Python 3.13+ Compatibility"""
import subprocess
import sys
import os
import platform

def run_command(cmd):
    """Run command and return success status"""
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr

def check_python_version():
    """Check if Python version is 3.7+"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 7:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} detected. Requires Python 3.7+")
        return False

def install_dependencies():
    """Install dependencies with fallback options"""
    print("📦 Installing dependencies...")
    
    # Try different installation methods
    methods = [
        ("pip install -r requirements.txt", "Standard pip install"),
        ("pip install -r requirements-py313.txt", "Python 3.13+ compatible versions"),
        ("pip install --only-binary=all -r requirements.txt", "Pre-compiled wheels only"),
        ("pip install --no-build-isolation -r requirements.txt", "No build isolation"),
    ]
    
    for cmd, description in methods:
        print(f"   Trying: {description}")
        success, output = run_command(cmd)
        if success:
            print(f"   ✅ {description} succeeded")
            return True
        else:
            print(f"   ❌ {description} failed")
            if "Microsoft Visual C++" in output or "link.exe" in output:
                print("   💡 Hint: Install Microsoft Visual C++ Build Tools")
    
    # Conda fallback
    print("   Trying conda as fallback...")
    conda_cmd = "conda install -c conda-forge fastapi uvicorn httpx pydantic python-multipart -y"
    success, _ = run_command(conda_cmd)
    if success:
        print("   ✅ Conda install succeeded")
        return True
    
    return False

def create_minimal_requirements():
    """Create minimal requirements without problematic packages"""
    minimal_reqs = """# Minimal requirements for Python 3.13+
fastapi>=0.100.0
uvicorn>=0.20.0
httpx>=0.25.0
typing-extensions>=4.0.0
"""
    
    with open("requirements-minimal.txt", "w") as f:
        f.write(minimal_reqs)
    
    print("📝 Created requirements-minimal.txt")
    success, _ = run_command("pip install -r requirements-minimal.txt")
    return success

def main():
    print("🤖 Agentic Governance System - Python 3.13+ Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return
    
    # Try to install dependencies
    if install_dependencies():
        print("✅ Dependencies installed successfully")
    else:
        print("⚠️  Standard installation failed. Trying minimal setup...")
        if create_minimal_requirements():
            print("✅ Minimal setup completed")
            print("⚠️  Some features may be limited")
        else:
            print("❌ Installation failed")
            print("\n🔧 Manual Installation Options:")
            print("1. Install Visual Studio Build Tools:")
            print("   https://visualstudio.microsoft.com/visual-cpp-build-tools/")
            print("2. Use conda instead of pip:")
            print("   conda install -c conda-forge fastapi uvicorn httpx")
            print("3. Use Python 3.11 or 3.12 instead of 3.13")
            return
    
    # Create directories
    print("📁 Creating directories...")
    os.makedirs("logs", exist_ok=True)
    
    # Test installation
    print("🧪 Testing installation...")
    try:
        import fastapi
        import uvicorn
        import httpx
        print("✅ All core packages imported successfully")
        
        # Test optional packages
        try:
            import pydantic
            print("✅ Pydantic available")
        except ImportError:
            print("⚠️  Pydantic not available (validation features limited)")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return
    
    print("\n🚀 Setup completed!")
    print("   Start server: python server.py")
    print("   Access UI: http://localhost:8000/ui")
    
    if platform.system() == "Windows":
        print("\n💡 Windows Tips:")
        print("   - Use Windows Terminal for better experience")
        print("   - Consider using WSL2 for Linux compatibility")
        print("   - Install Git Bash for Unix-like commands")

if __name__ == "__main__":
    main()