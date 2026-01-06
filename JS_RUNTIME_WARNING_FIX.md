# JavaScript Runtime Warning Fix

## Issue Identified

The warnings you're seeing:
```
WARNING: [youtube] Skipping unsupported client "w"
WARNING: [youtube] Skipping unsupported client "e"  
WARNING: [youtube] Skipping unsupported client "b"
WARNING: [youtube] No supported JavaScript runtime could be found.
```

### Root Causes

1. **Node.js Version Too Old**
   - Current: Node.js v12.22.9
   - Required: Node.js v14+ (preferably v16+ or v18+)
   - yt-dlp detects Node.js but marks it as "unsupported" because v12 is too old

2. **Player Client Issue**
   - The "w", "e", "b" warnings come from selecting "web" as player_client
   - Fixed by removing "web" from player_client choices

## Fixes Applied

### 1. Fixed Player Client Selection
- **Changed:** Removed "web" from player_client options
- **Now uses:** Only `['android', 'ios']` (both are more reliable)
- **Location:** `integration/ytdlp_wrapper.py` line 87

### 2. Added Node.js Version Check
- **Added:** Version validation to ensure Node.js v14+
- **Behavior:** 
  - If Node.js v14+ is found → uses Node.js
  - If Node.js < v14 → falls back to Deno (if available)
  - If neither → no JS runtime configured
- **Location:** `integration/ytdlp_wrapper.py` lines 68-90

## Solutions

### Option 1: Upgrade Node.js (Recommended)

**On Ubuntu/Debian:**
```bash
# Install Node.js v18 LTS
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Verify
node --version  # Should show v18.x.x or higher
```

**On other systems:**
- Visit: https://nodejs.org/
- Download and install Node.js v18 LTS or higher

### Option 2: Install Deno (Alternative)

Deno is enabled by default in yt-dlp and doesn't require a specific version:

```bash
# Install Deno
curl -fsSL https://deno.land/install.sh | sh

# Add to PATH (add to ~/.bashrc or ~/.zshrc)
export DENO_INSTALL="$HOME/.deno"
export PATH="$DENO_INSTALL/bin:$PATH"

# Verify
deno --version
```

### Option 3: Continue Without JS Runtime

The system will work but with limitations:
- Some YouTube formats may be missing
- Extraction may be slower
- Some features may not work

## Current Status

```
Node.js: v12.22.9 (detected but unsupported by yt-dlp)
Status: ⚠️  Version too old - upgrade needed
```

## Verification

After upgrading Node.js or installing Deno:

```bash
source venv/bin/activate
python -c "
from integration.ytdlp_wrapper import EnhancedYtDlpWrapper
w = EnhancedYtDlpWrapper()
opts = w._build_ydl_opts()
print('JS Runtime:', opts.get('js_runtimes', 'Not configured'))
"
```

## Expected Output After Fix

When using Node.js v14+ or Deno:
- ✅ No "unsupported client" warnings
- ✅ No "No supported JavaScript runtime" warning
- ✅ Better YouTube extraction capabilities
- ✅ More format options available

## Notes

- The player_client "web" issue is fixed (removed from options)
- Node.js version check is now implemented
- System will automatically use Deno if Node.js is too old
- All warnings should disappear after upgrading Node.js or installing Deno

