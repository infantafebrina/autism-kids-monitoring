import os
import urllib.request
import json
import time

items = {
    'apple': 'Apple',
    'dog': 'Dog',
    'car': 'Car',
    'balloon': 'Toy_balloon',
    'banana': 'Banana',
    'cat': 'Cat',
    'sun': 'Sun',
    'leaf': 'Leaf',
    'water_drop': 'Drop_(liquid)',
    'orange': 'Orange_(fruit)',
    'grapes': 'Grape',
    'cow': 'Dairy_cattle',
    'horse': 'Horse',
    'pig': 'Pig',
    'rooster': 'Rooster',
    'frog': 'Frog',
    'flower': 'Flower',
    'star': 'Star'
}

os.makedirs('images', exist_ok=True)

for filename, title in items.items():
    try:
        url = f"https://en.wikipedia.org/w/api.php?action=query&titles={title}&prop=pageimages&format=json&pithumbsize=500"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        res = urllib.request.urlopen(req)
        data = json.loads(res.read())
        pages = data['query']['pages']
        page = list(pages.values())[0]
        if 'thumbnail' in page:
            img_url = page['thumbnail']['source']
            print(f"Downloading {filename}.jpg from {img_url}")
            req_img = urllib.request.Request(img_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req_img) as response, open(f"images/{filename}.jpg", 'wb') as out_file:
                out_file.write(response.read())
        else:
            print(f"No image found for {title}")
    except Exception as e:
        print(f"Failed to download {title}: {e}")
    time.sleep(0.5)
