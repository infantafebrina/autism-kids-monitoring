import os
import urllib.request
import json
import time

items = {
    'sun': 'Sun',
    'grapes': 'Grape',
    'horse': 'Horse',
    'rooster': 'Chicken',
    'frog': 'Frog',
    'star': 'Star'
}

for filename, title in items.items():
    try:
        url = f"https://en.wikipedia.org/w/api.php?action=query&titles={title}&prop=pageimages&format=json&pithumbsize=500"
        req = urllib.request.Request(url, headers={'User-Agent': 'AutismAppBot/1.0'})
        res = urllib.request.urlopen(req)
        data = json.loads(res.read())
        pages = data['query']['pages']
        page = list(pages.values())[0]
        if 'thumbnail' in page:
            img_url = page['thumbnail']['source']
            print(f"Downloading {filename}.jpg from {img_url}")
            time.sleep(1)
            req_img = urllib.request.Request(img_url, headers={'User-Agent': 'AutismAppBot/1.0'})
            with urllib.request.urlopen(req_img) as response, open(f"images/{filename}.jpg", 'wb') as out_file:
                out_file.write(response.read())
        else:
            print(f"No image found for {title}")
    except Exception as e:
        print(f"Failed to download {title}: {e}")
    time.sleep(2)
