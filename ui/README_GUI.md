# 🎨 DeepIntel Video Suite - Modern Desktop UI

Modern CustomTkinter GUI application with glass morphism design, gradient effects, and real-time API integration.

## Features

✨ **Modern Design**
- Dark mode with neon accents (#00FF88, #0088FF, #FF0088)
- Glass morphism cards with gradient borders
- Smooth animations and transitions
- Professional typography (Poppins, Segoe UI Variable)

🎮 **Interactive Elements**
- Navigation sidebar with 6 main sections
- Statistics widgets with real-time updates
- Download cards with progress tracking
- Status bar with API connection info
- Responsive layout (1200x800 minimum)

🔗 **API Integration**
- Connects to Flask API on localhost:5000
- Real-time data sync from archives
- Health checks and status monitoring
- Background update thread (5s interval)

## Installation

```bash
pip install customtkinter pillow requests
```

## Usage

### Start Backend API
```bash
python app_mobile.py
```

This runs Flask on http://localhost:5000

### Start Desktop GUI
```bash
python gui_modern.py
```

This launches the CustomTkinter application

## Architecture

```
┌─────────────────────────────────┐
│   CustomTkinter Desktop GUI     │  ← You are here
│   (gui_modern.py)               │
└──────────────┬──────────────────┘
               │ HTTP API calls
               ↓
┌─────────────────────────────────┐
│   Flask Web API                 │
│   (app_mobile.py)               │
│   Port: 5000                    │
└──────────────┬──────────────────┘
               │
               ↓
┌─────────────────────────────────┐
│   Core Video Downloader         │
│   (core/ modules)               │
└─────────────────────────────────┘
```

## UI Components

### Sidebar Navigation
- 🏠 Dashboard
- 📥 Downloads
- 📁 Archives
- 📊 Analytics
- 🛡️ Privacy
- ⚙️ Settings

### Dashboard Tab
- Statistics widgets (Total Files, Storage, Videos, Last Update)
- Download cards with progress bars
- Speed indicators and ETA timers
- Real-time status updates

### Status Bar
- API connection status
- Background task status
- Current time display

## Color Palette

```python
primary:        #00FF88 (Neon Green)
secondary:      #0088FF (Neon Blue)
accent:         #FF0088 (Neon Pink)
background:     #0A0A0A (Deep Dark)
card:           #1A1A1A (Card Dark)
text_primary:   #FFFFFF (White)
text_secondary: #888888 (Gray)
```

## Threading Model

- Main Thread: UI rendering
- API Thread: Background data fetches (5s interval)
- Updates queued via `self.after()` for thread-safe UI updates

## Future Enhancements

- Lottie-like loading animations
- Real-time speed graphs
- Dark/Light theme toggle
- Fully responsive design with breakpoints
- GDPR consent modal
- Advanced download management
- Custom theme editor
- Export data functionality

## Requirements

- Python 3.9+
- CustomTkinter 5.2+
- Pillow 10.0+
- Requests 2.31+
- Flask API running on localhost:5000

## Status

✅ Production Ready
- Connected to Flask API
- Real-time data sync
- Smooth animations
- Professional design
- Thread-safe operations
