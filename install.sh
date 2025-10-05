#!/bin/bash
# MyFinanceHub Installation Script
# Developed by: Lalit Nayyar (lalitnayyar@gmail.com)

echo "💰 MyFinanceHub Installation"
echo "=============================="
echo ""

# Check Python version
echo "🔍 Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed!"
    echo "Please install Python 3.11 or higher:"
    echo "  sudo apt update"
    echo "  sudo apt install python3 python3-venv python3-pip"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✅ Found Python $PYTHON_VERSION"

# Check if python3-venv is installed
echo ""
echo "🔍 Checking python3-venv..."
if ! python3 -m venv --help &> /dev/null; then
    echo "⚠️  python3-venv is not installed!"
    echo "Installing python3-venv..."
    sudo apt update
    sudo apt install -y python3-venv python3-full
fi

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠️  Virtual environment already exists. Removing..."
    rm -rf venv
fi

python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment!"
    exit 1
fi
echo "✅ Virtual environment created"

# Activate virtual environment
echo ""
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "📦 Installing dependencies (this may take a few minutes)..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies!"
    exit 1
fi
echo "✅ Dependencies installed"

# Create necessary directories
echo ""
echo "📁 Creating directories..."
mkdir -p data
mkdir -p logs
echo "✅ Directories created"

# Copy environment file
echo ""
echo "⚙️  Setting up configuration..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ Created .env file from template"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file with your API keys:"
    echo "   - EXCHANGERATE_API_KEY (get from https://www.exchangerate-api.com/)"
    echo "   - DEEPSEEK_API_KEY (get from https://platform.deepseek.com/)"
else
    echo "✅ .env file already exists"
fi

# Initialize sample data (optional)
echo ""
read -p "Do you want to initialize sample data? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📊 Initializing sample data..."
    python init_sample_data.py
    echo "✅ Sample data initialized"
fi

# Installation complete
echo ""
echo "=============================="
echo "✅ Installation Complete!"
echo "=============================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys:"
echo "   nano .env"
echo ""
echo "2. Start the application:"
echo "   ./start_all.sh"
echo ""
echo "3. Access the application:"
echo "   Frontend: http://localhost:8501"
echo "   Backend:  http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "For help, see QUICKSTART.md or contact lalitnayyar@gmail.com"
echo ""
