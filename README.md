# Amplenote Alfred Workflow

Search and open your Amplenote notes directly from Alfred.

## Installation

### 1. Get API Credentials

1. Go to your [Amplenote API settings](https://www.amplenote.com/account/api)
2. Copy your **Client Key**

### 2. Authorize the App

Run the OAuth flow to get access tokens:

```bash
python3 oauth_listener.py
```

Open the URL shown in browser, authorize, and the script will capture the token.

### 3. Save Credentials

Run the setup script:

```bash
python3 setup.py
```

Or manually create `~/.config/amplenote/config.json`:

```json
{
  "client_id": "YOUR_CLIENT_ID",
  "access_token": "YOUR_ACCESS_TOKEN",
  "refresh_token": "YOUR_REFRESH_TOKEN",
  "expires_at": 1234567890
}
```

### 4. Install Workflow

Build and install:

```bash
cd Amplenote.alfredworkflow
zip ../Amplenote-Search.alfredworkflow info.plist search_notes.py
open ../Amplenote-Search.alfredworkflow
```

## Usage

Type in Alfred: `an <search query>`

- `an blackbird` - Find notes containing "blackbird"
- `an` - Show most recent notes
- `an INBOX` - Find notes with "INBOX" tag

Press **Enter** to open the note in browser.

## Files

- `Amplenote.alfredworkflow/` - Workflow source files
  - `search_notes.py` - Main search script
  - `info.plist` - Alfred workflow configuration
- `setup.py` - Credential setup helper
- `oauth_listener.py` - OAuth callback listener

## API Reference

- [Amplenote API Documentation](https://www.amplenote.com/api_documentation)
- Base URL: `https://api.amplenote.com/v4`
