"""Check Python names, data paths, installed interfaces and the embedded scanner."""
from pathlib import Path
import builtins,symtable,subprocess,inspect,importlib.metadata as md,sys,shutil
from playwright.sync_api import Page,Locator,FileChooser,ElementHandle
from test_portal import a
source=Path('agent.py').read_text()
top=symtable.symtable(source,'agent.py','exec')
def check(t):
    for symbol in t.get_symbols():
        key=symbol.get_name()
        if symbol.is_referenced() and symbol.is_global() and key not in top.get_identifiers() and not hasattr(builtins,key):
            raise NameError((key,t.get_name()))
    for sub in t.get_children():check(sub)
check(top)
for fn in [Page.expect_file_chooser,Locator.is_enabled,Locator.click,Locator.set_input_files,FileChooser.set_files]:
    if 'timeout' not in inspect.signature(fn).parameters:raise TypeError(fn)
print('PASS Python global name scan and installed Playwright method signatures')
print('Python',sys.version.split()[0],'Playwright',md.version('playwright'),'pypdf',md.version('pypdf'))
if shutil.which('node'):
    subprocess.run(['node','--check'],input='('+a.SCAN81+')',text=True,check=True)
    subprocess.run(['node','test_scanner.js'],check=True)
else:print('Node unavailable. JavaScript stub tests were not run.')

if shutil.which("node"):
    for file in Path('browser').glob('*.js'):
        subprocess.run(['node','--check'], input='('+file.read_text()+')', text=True, check=True)
