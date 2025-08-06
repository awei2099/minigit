# Mini Git - Complete Version Control System

A full-stack version control system with both command-line interface and modern web frontend, demonstrating Git concepts through a working implementation.

## 🌟 What You'll Build

### Backend (Python)
- **Content-addressable storage** using SHA-1 hashing
- **Git objects**: Blobs, Trees, and Commits
- **Staging area** management
- **Commit history** tracking
- **REST API** for frontend integration

### Frontend (React)
- **Interactive dashboard** with repository overview
- **D3.js commit graph** visualization
- **File management** interface
- **Real-time status** updates
- **Modern dark theme** UI

## 🏗️ Architecture

```
mini-git/
├── core/                    # Core Git objects
│   ├── repository.py       # Repository management
│   ├── index.py           # Staging area
│   ├── commit.py          # Commit objects
│   ├── tree.py            # Tree objects
│   └── blob.py            # File content objects
├── utils/                  # Utilities
│   ├── hash_utils.py      # SHA-1 hashing
│   └── file_utils.py      # File operations
├── backend/                # Flask API server
│   ├── app.py             # REST API endpoints
│   └── requirements.txt   # Python dependencies
├── frontend/               # React application
│   ├── src/               # React components
│   ├── public/            # Static assets
│   └── package.json       # Node dependencies
├── mini_git.py            # CLI application
└── start_dev.sh           # Development startup script
```

## 🚀 Quick Start

### Prerequisites
- Python 3.6+
- Node.js 16+
- npm or yarn

### Installation

1. **Clone and navigate to the project**
   ```bash
   cd mini-git
   ```

2. **Install Python dependencies**
   ```bash
   pip install flask flask-cors python-dotenv
   ```

3. **Install Node.js dependencies**
   ```bash
   cd frontend
   npm install
   cd ..
   ```

4. **Start the development environment**
   ```bash
   ./start_dev.sh
   ```

5. **Open your browser**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000

## 🎯 Features

### Command Line Interface
```bash
# Initialize repository
python3 mini_git.py init

# Add files to staging
python3 mini_git.py add <filename>

# Create commit
python3 mini_git.py commit -m "Your message"

# View status
python3 mini_git.py status

# View commit history
python3 mini_git.py log

# View changes
python3 mini_git.py diff
```

### Web Interface
- **Dashboard**: Repository overview with statistics
- **Repository**: Initialize and manage repositories
- **Commits**: Interactive commit history visualization
- **Files**: Browse and manage repository files

## 🎨 Visual Features

### Interactive Commit Graph
- D3.js-powered visualization
- Hover effects and animations
- Timeline-based layout
- Commit metadata display

### File Status Indicators
- Color-coded file status
- Visual diff highlighting
- Real-time status updates
- Drag-and-drop file management

### Modern UI/UX
- Dark theme optimized for developers
- Responsive design
- Smooth animations
- Intuitive navigation

## 🔧 Technical Implementation

### Backend Architecture
1. **Content-Addressable Storage**: SHA-1 hashing for object identification
2. **Object Types**: Blobs (files), Trees (directories), Commits (snapshots)
3. **Staging Area**: Index management for preparing commits
4. **REST API**: Flask endpoints for frontend communication

### Frontend Architecture
1. **React Hooks**: Custom hooks for Git operations
2. **D3.js Visualization**: Interactive commit graphs
3. **Tailwind CSS**: Utility-first styling
4. **Axios**: HTTP client for API communication

## 📚 Learning Objectives

### Git Concepts
- **Content-addressable storage**: How Git identifies objects
- **Object types**: Understanding blobs, trees, and commits
- **Staging area**: How Git prepares files for commits
- **Commit history**: How Git tracks changes over time

### Web Development
- **React patterns**: Hooks, context, and component composition
- **Data visualization**: D3.js for interactive charts
- **API design**: RESTful endpoints and error handling
- **Modern CSS**: Tailwind CSS and responsive design

### Full-Stack Development
- **Backend API**: Flask server with CORS support
- **Frontend integration**: React with API communication
- **Development workflow**: Hot reloading and debugging
- **Deployment**: Production builds and static serving

## 🚀 Advanced Features

### Extensibility
- **Plugin system**: Easy to add new Git commands
- **Custom visualizations**: Extensible D3.js components
- **API endpoints**: RESTful design for easy extension
- **Component library**: Reusable React components

### Performance
- **Lazy loading**: Components load on demand
- **Caching**: API response caching
- **Optimization**: React.memo and useMemo
- **Bundle splitting**: Code splitting for faster loads

## 🎯 Next Steps

### Possible Enhancements
1. **Branch Management**: Multiple branches and switching
2. **Merge Operations**: Visual merge conflict resolution
3. **Remote Operations**: Push/pull from remote repositories
4. **Advanced Diffing**: Line-by-line change visualization
5. **Performance Optimizations**: Pack files and delta compression
6. **Mobile Support**: Progressive Web App features

### Learning Extensions
1. **Testing**: Unit tests for both backend and frontend
2. **CI/CD**: GitHub Actions for automated testing
3. **Documentation**: API documentation with Swagger
4. **Monitoring**: Application performance monitoring

## 🤝 Contributing

This is an educational project designed to teach:
- Git internals and version control concepts
- Modern web development with React
- Full-stack application architecture
- Data visualization techniques

Feel free to:
- Add new features
- Improve documentation
- Fix bugs
- Add tests
- Enhance visualizations

## 📄 License

This project is for educational purposes and demonstrates:
- Version control system design
- Modern web development practices
- Interactive data visualization
- Full-stack application architecture

---

**Built with ❤️ for learning Git and modern web development**
