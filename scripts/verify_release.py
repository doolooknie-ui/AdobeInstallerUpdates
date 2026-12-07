from pathlib import Path
import hashlib,json,os,re,subprocess,zipfile
root=Path('release-feed')
subprocess.run(['openssl','dgst','-sha256','-verify','publisher-public.pem','-signature',str(root/'latest.json.sig'),str(root/'latest.json')],check=True)
m=json.loads((root/'latest.json').read_text(encoding='utf-8-sig'))
v=m['Version']
if not re.fullmatch(r'\d+\.\d+\.\d+\.\d+',v):raise ValueError('Invalid version')
repo=os.environ.get('GITHUB_REPOSITORY','doolooknie-ui/AdobeInstallerUpdates')
display=m.get('DisplayVersion') or v
if m.get('DisplayVersion'):
 if not re.fullmatch(r'[1-9]\d*\.\d+\.\d+',display):raise ValueError('Invalid public version')
 a,b,c=map(int,display.split('.'))
 if a>65528 or b>65534 or c>65534 or v!=f'{a+7}.{b}.{c}.0':raise ValueError('Public/internal version mismatch')
name=f'AdobeInstaller-{display}.zip'
if m['PackageUrl']!=f'https://github.com/{repo}/releases/download/v{display}/{name}':raise ValueError('Unexpected download address')
p=root/name
if not 0<p.stat().st_size<=128*1024*1024 or p.stat().st_size!=m['Size']:raise ValueError('Invalid package size')
if hashlib.sha256(p.read_bytes()).hexdigest()!=m['Sha256'].lower():raise ValueError('Package hash mismatch')
with zipfile.ZipFile(p) as z:
 if z.namelist()!=['AdobeInstaller.exe']:raise ValueError('Package must contain exactly one EXE')
 if z.getinfo('AdobeInstaller.exe').file_size>128*1024*1024:raise ValueError('Executable too large')
 data=z.read('AdobeInstaller.exe')
 if not data.startswith(b'MZ'):raise ValueError('Not a Windows executable')
 (root/'AdobeInstaller.exe').write_bytes(data)
print(f'Verified release {display} (internal {v}): signature, size, hash and single EXE payload passed')
