"""One scheduled backup invocation, intended for cron/Task Scheduler."""
from datetime import datetime,timezone
from pathlib import Path
import os
from backup import copy_verified,ROOT
folder=Path(os.getenv('BACKUP_DIR',ROOT/'backups')); folder.mkdir(parents=True,exist_ok=True)
name=datetime.now(timezone.utc).strftime('hanani-%Y%m%d-%H%M%S.db')
copy_verified(os.getenv('HANANI_DB',str(ROOT/'data/hanani.db')),folder/name)
print('Verified backup:',folder/name)
