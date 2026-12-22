# Reading Speed Trainer

An offline Python desktop app for practising reading speed and checking recall after a passage.

## Features
- Read built-in passages or import a text file.
- Adjust speed from 50 to 1,000 words per minute.
- Display one to five words at a time.
- Pause, resume and view reading speed and quiz results.
- Save session history in a local SQLite database.

## Run
With Python 3 and Tkinter installed:
```bash
python3 main.py
```

## Files
- main.py: application entry point
- reader.py: reading interface
- session.py: timing and quiz logic
- database.py: local history
- sample_passages.txt: three required practice passages

No internet connection or third-party Python packages are required. Keep the sample passages file beside the Python files.