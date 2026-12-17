"""高清入口统一使用离线电影队列。"""
import runpy,sys
from pathlib import Path
if __name__=='__main__':
 if 'gallery' not in sys.argv and 'setup' not in sys.argv:sys.argv.append('setup')
 runpy.run_path(str(Path(__file__).with_name('cinema.py')),run_name='__main__')
