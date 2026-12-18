from art import *
from xml.etree import ElementTree as ET
from streamlit.testing.v1 import AppTest
s='আলো আলো river <script>'
assert counts(s)[0][1]==2
img=render(s)
assert img==render(s) and img!=render(s,edition=1) and 'script' not in img
assert len(ET.fromstring(img).findall('.//{*}path'))==3
a=AppTest.from_file('app.py',default_timeout=15).run()
assert not a.exception
