import shutil
import urllib.request
import os

artifacts = {
    "apple": "apple_artifact_1774850954133.png",
    "balloon": "balloon_artifact_1774851058180.png",
    "car": "car_artifact_1774851020676.png",
    "cat": "cat_artifact_1774851143041.png",
    "dog": "dog_artifact_1774851084795.png",
    "flower": "flower_artifact_1774851186328.png"
}
brain_dir = r"C:\Users\Infanta Febrina\.gemini\antigravity\brain\23891724-4c82-4b33-8090-b0491449be7d"
dest_dir = "images"

for key, val in artifacts.items():
    src = os.path.join(brain_dir, val)
    dst = os.path.join(dest_dir, f"{key}.jpg")
    try:
        shutil.copy(src, dst)
        print(f"Copied {key}")
    except Exception as e:
        print(f"Error copying {key}: {e}")

images = {
    'frog': 'https://upload.wikimedia.org/wikipedia/commons/thumb/a/aa/North-American-bullfrog1.jpg/500px-North-American-bullfrog1.jpg',
    'rooster': 'https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Brown_Leghorn_rooster_in_Australia.jpg/500px-Brown_Leghorn_rooster_in_Australia.jpg',
    'pig': 'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3e/Domestic_pig.jpg/500px-Domestic_pig.jpg'
}
for name, url in images.items():
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'AutismAppBot/1.0'})
        res = urllib.request.urlopen(req)
        with open(os.path.join(dest_dir, f'{name}.jpg'), 'wb') as f:
            f.write(res.read())
        print(f"Downloaded {name}")
    except Exception as e:
        print(f"Error downloading {name}: {e}")
