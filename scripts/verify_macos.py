import hashlib,json,plistlib,re,subprocess,zipfile
from pathlib import Path
subprocess.run(['openssl','dgst','-sha256','-verify','macos-publisher-public.pem','-signature','macos/latest.json.sig','macos/latest.json'],check=True)
m=json.loads(Path('macos/latest.json').read_text());v=m['version'];assert re.fullmatch(r'(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)',v)
assert m['schema']==1 and m['product']=='com.doolook.adobeinstaller.native'
assert m['url']==f'https://raw.githubusercontent.com/doolooknie-ui/AdobeInstallerUpdates/main/macos/versions/{v}/AdobeInstallerMac_Update.zip'
p=Path('macos/versions')/v/'AdobeInstallerMac_Update.zip';assert p.stat().st_size==m['size'] and hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256']
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 for info in z.infolist():
  assert info.filename.startswith('AdobeInstallerMac.app/') and '..' not in info.filename.split('/') and '\\' not in info.filename and ((info.external_attr>>16)&0o170000)!=0o120000
 info=plistlib.loads(z.read('AdobeInstallerMac.app/Contents/Info.plist'));assert info['CFBundleIdentifier']==m['product'] and info['CFBundleShortVersionString']==v
 assert z.read('AdobeInstallerMac.app/Contents/Resources/update-public.pem').strip()==Path('macos-publisher-public.pem').read_bytes().strip()
print('Verified Mac '+v+'; Windows files untouched.')
