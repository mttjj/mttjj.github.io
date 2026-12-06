## Setup

1. **Install Bear 2.8 or later**:
   The build script uses Bear's command-line tool at
   `/Applications/Bear.app/Contents/MacOS/bearcli`.

2. **Initialize the virtual environment** (one-time):
   ```bash
   python3 setup.py
   ```
   This creates the venv and installs dependencies from `requirements.txt`.

## Launch Agent

1. Copy the plist to LaunchAgents:
   ```bash
   cp com.mttjj.update-website.plist ~/Library/LaunchAgents/
   ```

2. Load the job:
   ```bash
   launchctl load ~/Library/LaunchAgents/com.mttjj.update-website.plist
   ```

3. To unload:
   ```bash
   launchctl unload ~/Library/LaunchAgents/com.mttjj.update-website.plist
   ```

## Scripts

- `update_site.py`: Main orchestrator (runs sub-scripts in sequence)
- `setup.py`: One-time initialization (creates venv, installs deps)
- `export_notes.py`, `transform_taxonomies.py`, `transform_diets.py`, `move_files.py`, `perform_scm_operations.py`: Individual tasks
- `export_oscars.py`: Exports the Academy Award for Best Picture note to `data/oscars.json` for the `/oscars/` page
- `configuration.py`: Shared paths and logging
- `utils.py`: Shared utilities

`export_notes.py` reads tagged notes through `bearcli`; it no longer accesses
Bear's SQLite database directly.