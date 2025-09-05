#Author-Hackatime Integration
#Description-Hackatime time tracking integration for Fusion 360 with real-time display

import adsk.core, adsk.fusion, traceback
import threading
import time
import json
import urllib.request
import base64
import os
import tempfile

# =============================================================================
# CONFIGURATION - EDIT THESE VALUES
# =============================================================================
# Get your configuration from: https://hackatime.hackclub.com/my/wakatime_setup
# Copy the values from your [settings] section:

API_URL = ""  # Example: "https://hackatime.hackclub.com/api/hackatime/v1"
API_KEY = ""  # Example: "your-api-key-here"
HEARTBEAT_RATE_LIMIT = 30  # Seconds between heartbeats (default: 30)

# =============================================================================
# END CONFIGURATION
# =============================================================================

# Global variables
_app = None
_ui = None
_timer = None
_last_heartbeat = 0
_session_start_time = None
_status_timer = None
_time_palette = None

def run(context):
    ui = None
    try:
        global _app, _ui, _session_start_time
        _app = adsk.core.Application.get()
        _ui = _app.userInterface
        _session_start_time = time.time()
        
        # Check if configuration is set
        if not API_URL or not API_KEY:
            show_setup_instructions()
            return
        
        _ui.messageBox('🔍 Testing Hackatime connection...')
        
        # Test connection
        success, method = test_connection()
        
        if success:
            _ui.messageBox(f'✅ SUCCESS!\n\nConnected using: {method}\n\nFusion 360 time tracking is now active!\n\nView your stats at:\nhttps://hackatime.hackclub.com/')
            
            # Create time display palette
            create_time_palette()
            
            # Start tracking
            start_tracking()
        else:
            _ui.messageBox('❌ Connection failed.\n\nPossible issues:\n1. Check your API_URL and API_KEY in the script\n2. Visit hackatime.hackclub.com/my/wakatime_setup\n3. Server might be down\n4. Network/firewall blocking\n\nDouble-check your configuration at the top of the script.')
            
    except Exception as e:
        if _ui:
            _ui.messageBox(f'Script error: {str(e)}\n\nFull traceback:\n{traceback.format_exc()}')

def show_setup_instructions():
    """Show setup instructions for first-time users"""
    msg = """⚙️ HACKATIME SETUP REQUIRED

Before using this script, you need to:

1. 🌐 Create account at: hackatime.hackclub.com
2. 🔧 Visit setup page: hackatime.hackclub.com/my/wakatime_setup
3. 📋 Copy your configuration values
4. ✏️ Edit this script file and fill in:
   • API_URL (line ~15)
   • API_KEY (line ~16)

Example:
API_URL = "https://hackatime.hackclub.com/api/hackatime/v1"
API_KEY = "your-api-key-from-setup-page"

5. 💾 Save the script and run it again

The setup page will show you the exact values to use!"""
    
    _ui.messageBox(msg, "Setup Required")

def test_connection():
    """Test connection with user's Hackatime config"""
    methods_to_try = [
        ("WakaTime format (recommended)", test_wakatime_format),
        ("Bearer token", test_bearer_token),
        ("Direct API key header", test_api_key_header),
        ("Alternative endpoint", test_alt_endpoint)
    ]
    
    for method_name, test_func in methods_to_try:
        try:
            if test_func():
                return True, method_name
        except Exception as e:
            continue
    
    return False, "No method worked"

def test_wakatime_format():
    """Test with WakaTime-style Basic auth"""
    data = create_heartbeat_data()
    
    # WakaTime format: API key as username, empty password
    credentials = base64.b64encode(f"{API_KEY}:".encode()).decode()
    
    req = urllib.request.Request(
        f"{API_URL}/users/current/heartbeats",
        data=json.dumps(data).encode('utf-8'),
        headers={
            'Authorization': f'Basic {credentials}',
            'Content-Type': 'application/json',
            'User-Agent': 'fusion360-hackatime/1.0'
        }
    )
    
    with urllib.request.urlopen(req, timeout=15) as response:
        return response.status in [200, 201, 202]

def test_bearer_token():
    """Test with Bearer token format"""
    data = create_heartbeat_data()
    
    req = urllib.request.Request(
        f"{API_URL}/users/current/heartbeats",
        data=json.dumps(data).encode('utf-8'),
        headers={
            'Authorization': f'Bearer {API_KEY}',
            'Content-Type': 'application/json',
            'User-Agent': 'fusion360-hackatime/1.0'
        }
    )
    
    with urllib.request.urlopen(req, timeout=15) as response:
        return response.status in [200, 201, 202]

def test_api_key_header():
    """Test with API key in X-API-Key header"""
    data = create_heartbeat_data()
    
    req = urllib.request.Request(
        f"{API_URL}/users/current/heartbeats",
        data=json.dumps(data).encode('utf-8'),
        headers={
            'X-API-Key': API_KEY,
            'Content-Type': 'application/json',
            'User-Agent': 'fusion360-hackatime/1.0'
        }
    )
    
    with urllib.request.urlopen(req, timeout=15) as response:
        return response.status in [200, 201, 202]

def test_alt_endpoint():
    """Test with alternative endpoint format"""
    data = create_heartbeat_data()
    
    credentials = base64.b64encode(f"{API_KEY}:".encode()).decode()
    
    # Try without the /hackatime part
    alt_url = API_URL.replace('/api/hackatime/v1', '/api/v1')
    
    req = urllib.request.Request(
        f"{alt_url}/users/current/heartbeats",
        data=json.dumps(data).encode('utf-8'),
        headers={
            'Authorization': f'Basic {credentials}',
            'Content-Type': 'application/json',
            'User-Agent': 'fusion360-hackatime/1.0'
        }
    )
    
    with urllib.request.urlopen(req, timeout=15) as response:
        return response.status in [200, 201, 202]

def create_time_palette():
    """Create a floating palette to display session time"""
    try:
        global _time_palette
        
        # Create palette
        _time_palette = _ui.palettes.add(
            'hackatime_time_display',
            'Hackatime Time Tracker',
            'hackatime_time_display',
            adsk.core.PaletteDisplayStates.PaletteDisplayStateHidden,  # Start hidden
            True,  # Show close button
            True,  # Resizable
            300,   # Width
            120    # Height
        )
        
        if _time_palette:
            # Set palette HTML content
            html_content = create_time_display_html()
            _time_palette.htmlFileURL = html_content
            
            # Show the palette
            _time_palette.isVisible = True
            _time_palette.dockingState = adsk.core.PaletteDockingStates.PaletteDockStateFloating
            
            # Start status update timer
            start_status_timer()
            
    except Exception as e:
        # If palette creation fails, just continue without it
        pass

def create_time_display_html():
    """Create HTML content for time display"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Hackatime Time Tracker</title>
        <style>
            body {
                font-family: 'Segoe UI', Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                margin: 0;
                padding: 15px;
                color: white;
                font-size: 14px;
                height: 90px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                text-align: center;
            }
            .time-display {
                font-size: 24px;
                font-weight: bold;
                margin-bottom: 5px;
                text-shadow: 0 2px 4px rgba(0,0,0,0.3);
            }
            .label {
                font-size: 12px;
                opacity: 0.9;
                margin-bottom: 2px;
            }
            .status {
                font-size: 11px;
                opacity: 0.8;
                font-style: italic;
            }
        </style>
    </head>
    <body>
        <div class="label">Session Time</div>
        <div class="time-display" id="sessionTime">00:00:00</div>
        <div class="status" id="status">⏱️ Tracking active</div>
        
        <script>
            function updateTime() {
                var startTime = """ + str(int(_session_start_time * 1000)) + """;
                var currentTime = new Date().getTime();
                var elapsed = Math.floor((currentTime - startTime) / 1000);
                
                var hours = Math.floor(elapsed / 3600);
                var minutes = Math.floor((elapsed % 3600) / 60);
                var seconds = elapsed % 60;
                
                var timeStr = String(hours).padStart(2, '0') + ':' +
                             String(minutes).padStart(2, '0') + ':' +
                             String(seconds).padStart(2, '0');
                
                document.getElementById('sessionTime').textContent = timeStr;
            }
            
            // Update every second
            setInterval(updateTime, 1000);
            updateTime(); // Initial call
        </script>
    </body>
    </html>
    """
    
    # Write HTML to temp file and return path
    temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False)
    temp_file.write(html)
    temp_file.close()
    
    return temp_file.name

def start_status_timer():
    """Start timer to update status periodically"""
    global _status_timer
    try:
        _status_timer = threading.Timer(10.0, update_status)
        _status_timer.daemon = True
        _status_timer.start()
    except:
        pass

def update_status():
    """Update the status display"""
    try:
        global _time_palette
        if _time_palette and _time_palette.isValid:
            current_time = time.time()
            elapsed = current_time - _session_start_time
            
            hours = int(elapsed // 3600)
            minutes = int((elapsed % 3600) // 60)
            
            status_text = f"⏱️ Active • {hours}h {minutes}m today"
            
            # Execute JavaScript to update status
            js_code = f"document.getElementById('status').textContent = '{status_text}';"
            _time_palette.sendInfoToHTML('update', js_code)
        
        # Schedule next update
        start_status_timer()
        
    except:
        pass

def create_heartbeat_data():
    """Create heartbeat data in WakaTime format"""
    try:
        app = adsk.core.Application.get()
        doc = app.activeDocument
        
        entity = "fusion360-session.f3d"
        project = "Fusion360-Project"
        
        if doc and doc.name:
            entity = f"{doc.name}.f3d"
            project = f"Fusion360-{doc.name}"
        
        return [{
            "time": time.time(),
            "entity": entity,
            "type": "file",
            "category": "designing",
            "project": project,
            "language": "Fusion 360",
            "is_write": False,
            "user_agent": "fusion360-hackatime/1.0"
        }]
    except:
        return [{
            "time": time.time(),
            "entity": "fusion360-session.f3d",
            "type": "file", 
            "category": "designing",
            "project": "Fusion360-Project",
            "language": "Fusion 360",
            "is_write": False,
            "user_agent": "fusion360-hackatime/1.0"
        }]

def send_heartbeat():
    """Send heartbeat using working authentication method"""
    try:
        data = create_heartbeat_data()
        
        # Try Bearer token first (most common working method)
        req = urllib.request.Request(
            f"{API_URL}/users/current/heartbeats",
            data=json.dumps(data).encode('utf-8'),
            headers={
                'Authorization': f'Bearer {API_KEY}',
                'Content-Type': 'application/json',
                'User-Agent': 'fusion360-hackatime/1.0'
            }
        )
        
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.status in [200, 201, 202]
            
    except Exception as e:
        # Fallback to WakaTime format
        try:
            data = create_heartbeat_data()
            credentials = base64.b64encode(f"{API_KEY}:".encode()).decode()
            
            req = urllib.request.Request(
                f"{API_URL}/users/current/heartbeats",
                data=json.dumps(data).encode('utf-8'),
                headers={
                    'Authorization': f'Basic {credentials}',
                    'Content-Type': 'application/json',
                    'User-Agent': 'fusion360-hackatime/1.0'
                }
            )
            
            with urllib.request.urlopen(req, timeout=10) as response:
                return response.status in [200, 201, 202]
        except:
            return False

def start_tracking():
    """Start background time tracking"""
    def track():
        while True:
            time.sleep(HEARTBEAT_RATE_LIMIT)
            send_heartbeat()
    
    # Start tracking thread
    thread = threading.Thread(target=track, daemon=True)
    thread.start()
    
    # Send initial heartbeat
    send_heartbeat()

def stop(context):
    """Clean up when script stops"""
    try:
        global _timer, _status_timer, _time_palette
        
        if _timer:
            _timer.cancel()
        if _status_timer:
            _status_timer.cancel()
        if _time_palette and _time_palette.isValid:
            _time_palette.isVisible = False
            
    except:
        pass
