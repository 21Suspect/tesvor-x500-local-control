"""Generate signed iPhone/Mac Shortcuts (one 'Get Contents of URL' POST each).
Reads the web login from ../esphome/secrets.yaml. The generated files contain the
login (as an Authorization header) -> they are git-ignored; never share them.
Usage (macOS):  python3 gen_shortcuts.py && open "Roboter starten.shortcut"
Name of the shortcut = file name = what you say to Siri."""
import base64, os, plistlib, re, subprocess
here = os.path.dirname(os.path.abspath(__file__))
sec = open(os.path.join(here, '..', 'esphome', 'secrets.yaml')).read()
g = lambda k: re.search(k + r': "(.*)"', sec).group(1)
auth = 'Basic ' + base64.b64encode(f"{g('web_user')}:{g('web_password')}".encode()).decode()
B = 'http://tesvor-x500.local'
tok = lambda s: {'Value': {'string': s}, 'WFSerializationType': 'WFTextTokenString'}
def action(url):
    return {'WFWorkflowActionIdentifier': 'is.workflow.actions.downloadurl',
            'WFWorkflowActionParameters': {'WFURL': url, 'WFHTTPMethod': 'POST', 'ShowHeaders': True,
              'WFHTTPHeaders': {'Value': {'WFDictionaryFieldValueItems': [
                  {'WFItemType': 0, 'WFKey': tok('Authorization'), 'WFValue': tok(auth)}]},
                  'WFSerializationType': 'WFDictionaryFieldValue'}}}
items = {
 'Roboter starten':     f'{B}/button/Smart%20Cleaning/press',
 'Staubsaugen':         f'{B}/button/Smart%20Cleaning/press',
 'Roboter stoppen':     f'{B}/button/Stop/press',
 'Roboter Ladestation': f'{B}/button/Go%20Charge/press',
 'Roboter Spot':        f'{B}/button/Spot%20Cleaning/press',
 'Roboter Kanten':      f'{B}/button/Edge%20Cleaning/press',
 'Roboter Zickzack':    f'{B}/button/Zickzack%20Wischen/press',
 'Wischen niedrig':     f'{B}/select/Wischintensit%C3%A4t/set?option=Niedrig',
 'Wischen standard':    f'{B}/select/Wischintensit%C3%A4t/set?option=Standard',
 'Wischen hoch':        f'{B}/select/Wischintensit%C3%A4t/set?option=Hoch',
 'Wischen aus':         f'{B}/select/Wischintensit%C3%A4t/set?option=Aus',
}
for name, url in items.items():
    wf = {'WFWorkflowClientVersion': '1200', 'WFWorkflowMinimumClientVersion': 900,
          'WFWorkflowMinimumClientVersionString': '900',
          'WFWorkflowIcon': {'WFWorkflowIconStartColor': 431817727, 'WFWorkflowIconGlyphNumber': 59511},
          'WFWorkflowTypes': [], 'WFWorkflowInputContentItemClasses': [],
          'WFWorkflowImportQuestions': [], 'WFWorkflowActions': [action(url)]}
    raw = os.path.join(here, 'raw_' + name + '.shortcut')
    plistlib.dump(wf, open(raw, 'wb'), fmt=plistlib.FMT_BINARY)
    out = os.path.join(here, name + '.shortcut')
    subprocess.run(['shortcuts', 'sign', '--mode', 'anyone', '--input', raw, '--output', out], check=True)
    os.remove(raw)
    print('created', out)
