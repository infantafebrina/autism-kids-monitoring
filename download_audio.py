import os
import json
import urllib.request
import urllib.parse

animals = {
    'cat': 'cat meow',
    'dog': 'dog bark',
    'cow': 'cow moo',
    'horse': 'horse neigh',
    'pig': 'pig grunt',
    'rooster': 'rooster crow',
    'frog': 'frog croak'
}

os.makedirs('audio', exist_ok=True)

for anim, query in animals.items():
    try:
        url = f"https://commons.wikimedia.org/w/api.php?action=query&list=search&srnamespace=6&srsearch={urllib.parse.quote(query + ' filetype:audio')}&format=json"
        req = urllib.request.Request(url, headers={'User-Agent': 'AutismAppBot/1.0'})
        res = urllib.request.urlopen(req)
        data = json.loads(res.read())
        results = data.get('query', {}).get('search', [])
        
        if not results:
            print(f"No audio found for {anim}")
            continue
            
        title = results[0]['title']
        print(f"Found {title} for {anim}")
        
        # Download via Special:FilePath
        download_url = f"https://commons.wikimedia.org/wiki/Special:FilePath/{urllib.parse.quote(title.replace('File:', ''))}"
        req_dl = urllib.request.Request(download_url, headers={'User-Agent': 'AutismAppBot/1.0'})
        with urllib.request.urlopen(req_dl) as dl_res, open(f"audio/{anim}.ogg", 'wb') as f:
            f.write(dl_res.read())
        print(f"Downloaded {anim}.ogg")
    except Exception as e:
        print(f"Failed {anim}: {e}")
