"""Public metadata only. Never downloads an asset, accepts a license, or uses a token."""
from pathlib import Path
import json
from urllib.request import urlopen, Request
from urllib.error import URLError
urls=Path(__file__).with_name('urls.txt').read_text().splitlines()
for url in urls:
 try:
  with urlopen(Request(url,headers={'User-Agent':'Film-Look03/1.0 (manual asset review)'}),timeout=10) as r:
   print(url,r.status)
   if 'api.sketchfab.com' in url:
    data=json.load(r)
    print({k:data.get(k) for k in ('name','isDownloadable','faceCount','vertexCount','animationCount','license')})
    print('Author:',data.get('user',{}).get('displayName'))
   elif 'api.polyhaven.com' in url:
    data=json.load(r)
    for channel,variants in data.items():
     if not isinstance(variants,dict):continue
     for resolution in ('4k','8k'):
      for fmt,file in variants.get(resolution,{}).items():
       if isinstance(file,dict) and 'url' in file:
        print(channel,resolution,fmt,file['url'],file.get('size'),file.get('md5'))
 except (URLError,ValueError,OSError) as exc:print(url,'unavailable',exc)
