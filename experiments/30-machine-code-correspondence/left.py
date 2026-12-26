from pathlib import Path
import time
print(round(float(Path('limit').read_text())-time.monotonic()+float(Path('origin').read_text()),1),'seconds left')
