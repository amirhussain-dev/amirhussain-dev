from streamlit.testing.v1 import AppTest
from pathlib import Path
import tempfile, shutil

def check(path):
    app = AppTest.from_file(str(path), default_timeout=20).run()
    assert not app.exception
    return app

base = Path(__file__).resolve().parent
app = check(base/'app.py')
assert app.metric[2].value == '360'
app.multiselect[0].select('Dhaka').run()
assert app.metric[2].value == '90'
app.radio[0].set_value('Monthly').run()
assert not app.exception
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)/'demo'
    shutil.copytree(base,folder,ignore=shutil.ignore_patterns('.git','.venv','__pycache__'))
    sample = folder/'sample.csv'
    sample.write_text('Area,Sales\n A ,"৳1,200"\nA,"৳1,200"\nB,bad\nC,-20\n')
    app = check(folder/'app.py')
    assert app.metric[0].value == '2,380.00'
    app.checkbox[0].check().run()
    assert app.metric[0].value == '1,180.00'
    sample.write_text('Area,Sales\nA,unknown\n')
    assert check(folder/'app.py').warning
print('Regression checks passed')
